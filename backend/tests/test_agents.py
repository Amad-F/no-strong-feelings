"""The LLM side of the pipeline, run against a fake model so no key or network is needed.

FunctionModel answers each agent's output tool directly. Which agent is asking is worked out
from the output schema, so the fake can play all four agents in one pipeline run.
"""

import asyncio
import json
import time

import pytest
from pydantic_ai.messages import ModelResponse, ToolCallPart, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from app import pipeline
from app.cv_parser import SAMPLE_CV
from app.schemas import Preferences, Roadmap

PROFILE = {
    "current_title": "Backend Engineer",
    "inferred_level": "Mid-Level",
    "domain": "Software Engineering",
    "skills": ["Python", "FastAPI", "Docker", "AWS"],
}

GAP = {
    "keywords": [
        {"keyword": "Kubernetes", "frequency_pct": 70, "category": "Tooling"},
        {"keyword": "Python", "frequency_pct": 90, "category": "Hard Skill", "on_cv": True},
        {"keyword": "Terraform", "frequency_pct": 55, "category": "Tooling"},
    ],
    "missing_paradigms": [],
    "is_cross_domain": False,
}


def prompt_text(messages) -> str:
    return next(p.content for m in messages for p in getattr(m, "parts", []) if isinstance(p, UserPromptPart))


def scout_answer(messages) -> dict:
    # one entry per numbered posting in the prompt
    count = int(prompt_text(messages).split("POSTINGS (")[1].split(")")[0])
    return {"postings": [{"id": i, "requirements": ["Kubernetes", "Python"]} for i in range(count)]}


def phases_answer(messages, cost: str = "$0", url: str | None = None) -> dict:
    frames = json.loads(prompt_text(messages))["timeframes"]
    milestone = {"type": "Course", "title": "Kubernetes basics", "cost": cost, "url": url}
    guide = {
        "unlock_at": "End of month 3",
        "target_section": "Projects",
        "keywords_to_add": ["Kubernetes"],
        "actionable_advice": "Add the cluster project.",
    }
    phases = [
        {"phase_number": i + 1, "timeframe": f, "theme": "Learn Kubernetes", "milestones": [milestone], "cv_injection_guide": guide}
        for i, f in enumerate(frames)
    ]
    return {"phases": phases}


def fake_model(answers: dict):
    """answers maps a field of the output schema ('current_title', 'postings', 'keywords', 'phases')
    to a dict, a function of the messages, or an exception to raise."""

    def respond(messages, info: AgentInfo) -> ModelResponse:
        tool = info.output_tools[0]
        fields = tool.parameters_json_schema.get("properties", {})
        answer = next(a for key, a in answers.items() if key in fields)
        if isinstance(answer, Exception):
            raise answer
        args = answer(messages) if callable(answer) else answer
        return ModelResponse(parts=[ToolCallPart(tool.name, args)])

    return FunctionModel(respond)


@pytest.fixture
def use_model(monkeypatch):
    def install(answers: dict):
        monkeypatch.setattr(pipeline, "llm_model", lambda: "test:fake")
        monkeypatch.setattr(pipeline, "agent_model", lambda: fake_model(answers))

    return install


async def run(prefs: Preferences | None = None) -> Roadmap:
    events = [e async for e in pipeline.run_pipeline(SAMPLE_CV, prefs or Preferences(target_track="DevOps Engineer"))]
    return Roadmap.model_validate(events[-1]["data"])


def job(description: str) -> dict:
    return {"title": "DevOps Engineer", "company": "Acme", "location": "Leeds", "description": description, "url": "", "source": "Adzuna"}


ALL_GOOD = {"current_title": PROFILE, "postings": scout_answer, "keywords": GAP, "phases": phases_answer}


@pytest.mark.anyio
async def test_all_four_agents_are_used_when_a_model_is_configured(use_model):
    use_model(ALL_GOOD)
    roadmap = await run()
    assert roadmap.summary.data_sources["llm_fallbacks"] == "none"
    assert roadmap.summary.current_profile == "Mid-Level Backend Engineer"
    assert [k.keyword for k in roadmap.summary.top_market_keywords] == ["Python", "Kubernetes", "Terraform"]
    assert all(m.title == "Kubernetes basics" for p in roadmap.phases for m in p.milestones)


@pytest.mark.anyio
async def test_scout_output_becomes_structured_postings(use_model):
    use_model(ALL_GOOD)
    jobs = [job("We use K8s.")]
    postings = await pipeline.agent2_scout(jobs, Preferences(target_track="DevOps Engineer"), "Local")
    assert postings[0].company == "Acme"
    assert postings[0].requirements == ["Kubernetes", "Python"]


@pytest.mark.anyio
async def test_postings_the_scout_skips_fall_back_to_keyword_matching(use_model):
    use_model({"postings": {"postings": []}})
    jobs = [job("Terraform and Docker.")]
    postings = await pipeline.agent2_scout(jobs, Preferences(target_track="DevOps Engineer"), "Local")
    assert "Docker" in postings[0].requirements


@pytest.mark.anyio
async def test_a_failing_provider_still_produces_a_full_plan(use_model):
    use_model({key: RuntimeError("provider is down") for key in ALL_GOOD})
    roadmap = await run()
    assert roadmap.phases
    assert roadmap.summary.current_profile == "Mid-Level Software Engineer"  # the offline profiler's reading
    # the summary says which agents fell back, so a provider outage is visible in the output
    assert set(roadmap.summary.data_sources["llm_fallbacks"].split(", ")) == {"profiler", "scouts", "gap", "curriculum"}


@pytest.mark.anyio
async def test_a_plan_over_budget_is_replaced(use_model):
    use_model({**ALL_GOOD, "phases": lambda m: phases_answer(m, cost="$5,000")})
    roadmap = await run(Preferences(target_track="DevOps Engineer", budget="Up to $250"))
    total = sum(pipeline.cost_of(m.cost) for p in roadmap.phases for m in p.milestones)
    assert total <= 250
    assert all(m.title != "Kubernetes basics" for p in roadmap.phases for m in p.milestones)
    assert roadmap.summary.data_sources["llm_fallbacks"] == "curriculum"


@pytest.mark.anyio
async def test_links_the_model_made_up_are_removed(use_model):
    use_model({**ALL_GOOD, "phases": lambda m: phases_answer(m, url="https://made-up.example/k8s")})
    roadmap = await run()
    assert all(m.url is None for p in roadmap.phases for m in p.milestones)


@pytest.mark.anyio
async def test_links_from_the_curated_list_are_kept(use_model):
    url = pipeline.RESOURCES["Cloud & Infrastructure"][0]["url"]
    use_model({**ALL_GOOD, "phases": lambda m: phases_answer(m, url=url)})
    roadmap = await run()
    assert {m.url for p in roadmap.phases for m in p.milestones} == {url}


@pytest.mark.anyio
async def test_a_model_that_times_out_falls_back(monkeypatch):
    async def hang(messages, info: AgentInfo) -> ModelResponse:
        await asyncio.sleep(30)
        raise AssertionError("should have timed out first")

    monkeypatch.setenv("LLM_TIMEOUT", "0.2")
    monkeypatch.setattr(pipeline, "llm_model", lambda: "test:fake")
    monkeypatch.setattr(pipeline, "agent_model", lambda: FunctionModel(hang))

    started = time.perf_counter()
    roadmap = await run()
    assert roadmap.phases
    assert time.perf_counter() - started < 10
