import pytest

from app.cv_parser import SAMPLE_CV
from app.fixtures import PROJECT_IDEAS
from app.pipeline import (
    agent1_profile,
    compute_timeline,
    cost_of,
    estimate_total,
    infer_domain,
    llm_model,
    on_cv,
    phase_frames,
    rank_ideas,
    run_pipeline,
)
from app.schemas import CVProfile, GapAnalysis, MarketKeyword, Preferences, Roadmap
from app.taxonomy import DOMAIN_OF_ROLE, budget_value


def test_offline_mode_has_no_llm():
    assert llm_model() is None


@pytest.mark.parametrize(
    "cost,expected",
    [(None, 0), ("$0", 0), ("Free", 0), ("$150", 150), ("$49/mo", 98), ("$1,200", 1200), ("$300–$400", 400)],
)
def test_cost_of(cost, expected):
    assert cost_of(cost) == expected


def test_on_cv_matches_heads_and_alternatives():
    assert on_cv("Docker", ["docker"])
    assert on_cv("AWS / Azure / GCP", ["Azure"])
    assert on_cv("Python Scripting", ["Python"])
    assert not on_cv("Kubernetes", ["Docker"])


def test_infer_domain():
    assert infer_domain(["PyTorch", "Pandas", "NLP"]) == "AI & Data"
    assert infer_domain(["Burp Suite", "OWASP", "Nmap"]) == "Security"


def test_phase_frames_match_duration():
    assert len(phase_frames(6)) == 2
    assert len(phase_frames(12)) == 4
    assert phase_frames(24)[-1] == "Months 19–24"


def _profile(level="Mid-Level", domain="AI & Data"):
    return CVProfile(current_title="Engineer", inferred_level=level, domain=domain, skills=["Python"])


def _gap(n_missing=0, cross=False):
    kws = [MarketKeyword(keyword=f"skill{i}", frequency_pct=60, category="Hard Skill") for i in range(n_missing)]
    return GapAnalysis(keywords=kws, missing_paradigms=[], is_cross_domain=cross)


def test_timeline_same_field_one_level_is_short():
    prefs = Preferences(target_track="Data Scientist", target_level="Senior", hours_per_week="10–20 hrs/week")
    months, why = compute_timeline(_profile("Mid-Level"), _gap(2), prefs)
    assert months == 6
    assert "step up a level" in why


def test_timeline_little_time_is_long():
    prefs = Preferences(target_track="Data Scientist", target_level="Senior", hours_per_week="Under 5 hrs/week")
    months, _ = compute_timeline(_profile(), _gap(), prefs)
    assert months == 24


def test_timeline_big_gap_doubles():
    prefs = Preferences(target_track="Data Scientist", target_level="Senior", hours_per_week="5–10 hrs/week")
    months, why = compute_timeline(_profile("Mid-Level"), _gap(20), prefs)
    assert months == 12
    assert "quite a bit to learn" in why


@pytest.mark.anyio
async def test_offline_profiler_reads_sample_cv():
    profile = await agent1_profile(SAMPLE_CV)
    assert profile.current_title == "Software Engineer"
    assert profile.inferred_level == "Mid-Level"
    assert "FastAPI" in profile.skills


async def _run(prefs: Preferences) -> tuple[list[dict], Roadmap]:
    events = [e async for e in run_pipeline(SAMPLE_CV, prefs)]
    assert events[-1]["type"] == "result"
    return events, Roadmap.model_validate(events[-1]["data"])


@pytest.mark.anyio
@pytest.mark.parametrize(
    "track,level,budget,style",
    [
        ("Data Scientist", "Senior", "Up to $250", "A bit of both"),
        ("Cloud Security Engineer", "Mid-Level", "Free only ($0)", "Learn by building"),
        ("UX Designer", "Junior", "Up to $1,000", "Guided courses"),
        ("Site Reliability Engineer (SRE)", "Lead / Architect", "Up to $500", "A bit of both"),
    ],
)
async def test_full_offline_pipeline(track, level, budget, style):
    prefs = Preferences(target_track=track, target_level=level, budget=budget, learning_style=style)
    events, roadmap = await _run(prefs)

    steps = [e for e in events if e["type"] == "step"]
    assert [e["step"] for e in steps if e["status"] == "done"] == [1, 2, 3, 4]

    s = roadmap.summary
    assert s.target_profile == f"{level} {track}"
    assert s.jobs_analyzed.global_ == 20 and s.jobs_analyzed.local == 10
    assert 0 < len(s.top_market_keywords) <= 18
    assert s.data_sources["llm"] == "offline"

    months = int(s.roadmap_duration.split()[0])
    assert len(roadmap.phases) == len(phase_frames(months))
    for phase in roadmap.phases:
        assert phase.milestones
        assert phase.cv_injection_guide.keywords_to_add

    # the plan must never cost more than the budget the user picked
    total = sum(cost_of(m.cost) for p in roadmap.phases for m in p.milestones)
    assert total <= budget_value(budget)
    assert estimate_total(roadmap.phases) == ("Free" if total == 0 else f"~${total:,}")


@pytest.mark.anyio
async def test_every_role_works_offline():
    for track in DOMAIN_OF_ROLE:
        _, roadmap = await _run(Preferences(target_track=track))
        assert roadmap.phases, track


@pytest.mark.anyio
async def test_offline_run_says_it_used_built_in_data():
    events, roadmap = await _run(Preferences(target_track="Data Engineer"))
    step2 = next(e for e in events if e["type"] == "step" and e["step"] == 2 and e["status"] == "done")
    assert "built-in market data" in step2["message"]
    assert roadmap.summary.data_sources["global_jobs"] == roadmap.summary.data_sources["local_jobs"] == "cached"
    assert roadmap.summary.data_sources["llm_fallbacks"] == "none"


def test_project_ideas_follow_the_role_not_just_the_area():
    ideas = rank_ideas(PROJECT_IDEAS["AI & Data"], ["Spark", "Airflow", "Kafka", "dbt"], "Data Engineer")
    assert "pipeline" in ideas[0][0].lower()
    # nothing is dropped, only reordered
    assert sorted(ideas) == sorted(PROJECT_IDEAS["AI & Data"])
