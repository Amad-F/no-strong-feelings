"""4-agent pipeline: CV Profiler -> (Global Scout || Local Scout) -> Gap & Timeline Strategist -> Curriculum Architect.

Every LLM agent returns a strictly validated Pydantic schema. If no LLM is configured (or a call fails),
each agent falls back to a deterministic implementation so the app always produces a roadmap.
"""

import asyncio
import contextvars
import json
import logging
import os
import re
from collections import Counter
from datetime import date
from typing import AsyncIterator

from .cv_parser import detect_skills
from .fixtures import DOMAIN_SIGNALS, PROJECT_IDEAS, RESOURCES, SKILL_LEXICON, bank_for
from .schemas import (
    CVInjectionGuide,
    CVProfile,
    GapAnalysis,
    JobPosting,
    JobsAnalyzed,
    MarketKeyword,
    Milestone,
    Phase,
    PhasesOut,
    Preferences,
    Roadmap,
    ScoutReport,
    Summary,
)
from .search import global_jobs, local_jobs, tavily_resources
from .taxonomy import DOMAIN_OF_ROLE, LEVELS, budget_value, hours_value

log = logging.getLogger(__name__)

LEVEL_JUMP_PTS = {0: 0, 1: 4, 2: 10, 3: 16, 4: 22, 5: 28}

PROVIDER_KEYS = {
    "anthropic": ["ANTHROPIC_API_KEY"],
    "openai": ["OPENAI_API_KEY"],
    "google-gla": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
    "groq": ["GROQ_API_KEY"],
    "google-vertex": ["GOOGLE_APPLICATION_CREDENTIALS"],
}


def llm_model() -> str | None:
    model = os.getenv("LLM_MODEL", "").strip()
    if not model or os.getenv("DEMO_OFFLINE", "").lower() in ("1", "true", "yes"):
        return None
    provider = model.split(":", 1)[0]
    keys = PROVIDER_KEYS.get(provider)
    if keys and not any(os.getenv(k) for k in keys):
        return None
    return model


# Which agents fell back to the offline version during the current pipeline run. A context variable so
# concurrent requests don't see each other's fallbacks.
_fallbacks: contextvars.ContextVar[list[str] | None] = contextvars.ContextVar("fallbacks", default=None)


def record_fallback(agent: str) -> None:
    used = _fallbacks.get()
    if used is not None and agent not in used:
        used.append(agent)


def agent_model():
    """The model the agents run on. A separate function so tests can swap in a fake one."""
    return llm_model()


async def run_agent(output_type, instructions: str, prompt: str):
    from pydantic_ai import Agent  # imported lazily so offline mode never needs it

    agent = Agent(agent_model(), output_type=output_type, instructions=instructions, retries=2)
    result = await asyncio.wait_for(agent.run(prompt), timeout=float(os.getenv("LLM_TIMEOUT", "60")))
    return result.output


def domain_of(role: str) -> str:
    return DOMAIN_OF_ROLE.get(role, "Software Engineering")


def infer_domain(skills: list[str]) -> str:
    s = {x.lower() for x in skills}
    scores = {domain: len(s & signals) for domain, signals in DOMAIN_SIGNALS.items()}
    return max(scores, key=scores.get)


def on_cv(keyword: str, skills: list[str]) -> bool:
    k = keyword.lower().strip()
    head = re.split(r" \(| & ", k)[0].strip()
    options = {k, head} | {o.strip() for o in head.split(" / ")}
    generic = (" scripting", " automation", " administration", " basics", " fundamentals", " pipelines", " (pandas)")
    options |= {o[: -len(g)] for o in list(options) for g in generic if o.endswith(g)}
    return any(s.lower().strip() in options for s in skills)


# ---------------- Agent 1: CV Profiler ----------------
async def agent1_profile(cv_text: str) -> CVProfile:
    if llm_model():
        try:
            return await run_agent(
                CVProfile,
                "You are a CV Profiler. Extract the candidate's current role, inferred seniority, primary domain and a normalized "
                "list of hard skills/tools (max 30). Infer level from responsibilities and scope, not only years.",
                cv_text[:12000],
            )
        except Exception as e:  # noqa: BLE001
            log.warning("CV profiler failed, using the offline version: %r", e)
            record_fallback("profiler")
    skills = detect_skills(cv_text)
    years = [int(y) for y in re.findall(r"(\d+)\+?\s*years?", cv_text.lower())]
    y = max(years) if years else 2
    level = "Junior" if y < 2 else "Mid-Level" if y < 5 else "Senior" if y < 9 else "Staff / Principal"
    first = next((ln.strip() for ln in cv_text.splitlines() if ln.strip()), "")
    title = first.split("—")[-1].strip() if "—" in first else "Tech Professional"
    return CVProfile(current_title=title[:60], inferred_level=level, domain=infer_domain(skills), skills=skills)


# ---------------- Agent 2: Market Scouts ----------------
def extract_requirements(text: str, role: str) -> list[str]:
    """Offline version: requirements from the role's bank and the skill lexicon that appear in the text."""
    text = text.lower()
    hits = []
    for k in [k for k, _, _ in bank_for(role)] + SKILL_LEXICON:
        core = k.split(" (")[0].split(" / ")[0].lower()
        if len(core) > 1 and k not in hits and re.search(r"(?<![a-z0-9])" + re.escape(core) + r"(?![a-z0-9])", text):
            hits.append(k)
    return hits


def _posting(job: dict, requirements: list[str]) -> JobPosting:
    return JobPosting(
        title=job["title"],
        company=job["company"],
        location=job["location"],
        url=job["url"],
        source=job["source"],
        requirements=requirements,
    )


async def agent2_scout(jobs: list[dict], prefs: Preferences, market: str) -> list[JobPosting]:
    """Turn raw job adverts into structured postings with a clean list of requirements each."""
    if llm_model() and jobs:
        try:
            listing = "\n\n".join(
                f"[{i}] {j['title']} @ {j['company']} ({j['location']}): {j['description'][:1500]}" for i, j in enumerate(jobs)
            )
            report = await run_agent(
                ScoutReport,
                f"You are a {market} Market Scout. For every job posting, list the concrete requirements it asks for. "
                "Merge synonyms into one common name ('EKS', 'K8s' -> 'Kubernetes'). Leave out years of experience, "
                "degrees and generic phrases like 'team player'. Return one entry per posting, using its number as the id.",
                f"TARGET ROLE: {prefs.target_level} {prefs.target_track}\n\nPOSTINGS ({len(jobs)}):\n{listing}",
            )
            by_id = {p.id: [r.strip() for r in p.requirements if r.strip()] for p in report.postings}
            postings = []
            for i, job in enumerate(jobs):
                # a posting the model skipped falls back to keyword matching rather than being lost
                reqs = by_id.get(i) or extract_requirements(job["title"] + " " + job["description"], prefs.target_track)
                postings.append(_posting(job, reqs))
            return postings
        except Exception as e:  # noqa: BLE001
            log.warning("%s market scout failed, using the offline version: %r", market, e)
            record_fallback("scouts")
    return [_posting(j, extract_requirements(j["title"] + " " + j["description"], prefs.target_track)) for j in jobs]


# ---------------- Agent 3: Gap & Timeline Strategist ----------------
def deterministic_keywords(postings: list[JobPosting], role: str, skills: list[str]) -> list[MarketKeyword]:
    cats = {k: c for k, c, _ in bank_for(role)}
    counts: Counter = Counter()
    for p in postings:
        counts.update(list(dict.fromkeys(p.requirements)))  # once per posting, in order, so ties rank the same every run
    n = max(len(postings), 1)
    items = []
    for k, c in counts.most_common(50):
        if k not in cats and any(k.lower() in b.lower() for b in cats):
            continue  # lexicon entry already represented inside a richer phrase
        items.append(
            MarketKeyword(keyword=k, frequency_pct=min(100, round(100 * c / n)), category=cats.get(k, "Hard Skill"), on_cv=on_cv(k, skills))
        )
        if len(items) == 18:
            break
    return items


async def agent3_gap(profile: CVProfile, postings: list[JobPosting], prefs: Preferences) -> GapAnalysis:
    target_domain = domain_of(prefs.target_track)
    if llm_model():
        try:
            corpus = "\n".join(f"[{i + 1}] {p.title} @ {p.company}: {', '.join(p.requirements)}" for i, p in enumerate(postings))
            gap = await run_agent(
                GapAnalysis,
                "You are a Gap & Timeline Strategist. Each posting below comes with the requirements the scouts extracted. "
                "Return the 12-18 most frequent ones, clustering anything that is still a synonym. frequency_pct = % of "
                "postings that ask for it. Set on_cv=true only if the candidate already has it. List the foundational "
                "paradigm shifts the candidate needs (0-3). is_cross_domain = the target is a different domain.",
                f"CANDIDATE: {profile.model_dump_json()}\nTARGET: {prefs.target_level} {prefs.target_track} (domain: {target_domain})\n\n"
                f"POSTINGS ({len(postings)}):\n{corpus[:40000]}",
            )
            gap.keywords.sort(key=lambda k: -k.frequency_pct)
            for k in gap.keywords:
                k.on_cv = k.on_cv or on_cv(k.keyword, profile.skills)
            return gap
        except Exception as e:  # noqa: BLE001
            log.warning("Gap strategist failed, using the offline version: %r", e)
            record_fallback("gap")
    cur_domain = profile.domain if profile.domain in RESOURCES else infer_domain(profile.skills)
    cross = cur_domain != target_domain
    return GapAnalysis(
        keywords=deterministic_keywords(postings, prefs.target_track, profile.skills),
        missing_paradigms=[f"{cur_domain} → {target_domain}"] if cross else [],
        is_cross_domain=cross,
    )


def compute_timeline(profile: CVProfile, gap: GapAnalysis, prefs: Preferences) -> tuple[int, str]:
    """Internal sizing of the roadmap. Returns (months, plain-language reason). The score itself is never shown."""
    cur = LEVELS.index(profile.inferred_level) if profile.inferred_level in LEVELS else 1
    tgt = LEVELS.index(prefs.target_level) if prefs.target_level in LEVELS else cur
    diff = max(0, tgt - cur)
    missing = [k for k in gap.keywords if not k.on_cv and k.frequency_pct >= 40 and k.category != "Soft Skill"]
    effort = 2 * len(missing) + 5 * len(gap.missing_paradigms) + LEVEL_JUMP_PTS.get(diff, 28)
    h = hours_value(prefs.hours_per_week)
    load = effort / h
    cross = gap.is_cross_domain
    step = "step up a level" if diff == 1 else f"climb {diff} levels" if diff > 1 else "keep your level"
    if h < 7:
        months, why = 24, "you're fitting learning around a busy schedule, so we've paced things to be sustainable"
    elif cross and diff >= 2:
        months, why = 24, f"you're moving into a new field and aiming to {step}"
    elif cross:
        if diff == 0 and h >= 15 and load < 2:
            months, why = 6, "your new field is close to what you already do, and you've got solid time to invest"
        else:
            months, why = 12, f"you're moving into a new field and aiming to {step}"
    elif diff <= 1:
        months, why = 6, f"you're staying in your field and aiming to {step}"
    elif diff == 2:
        months, why = 12, "you're aiming to climb two levels in your field"
    else:
        months, why = (12, f"you're aiming to {step} and putting in serious hours") if h >= 20 else (24, f"you're aiming to {step}")
    if load > 4 and months < 24:
        months, why = months * 2, why + ", and there's quite a bit to learn for the time you have"
    return months, why


def phase_frames(months: int) -> list[str]:
    if months == 6:
        return ["Months 1–3", "Months 4–6"]
    if months == 12:
        return ["Months 1–3", "Months 4–6", "Months 7–9", "Months 10–12"]
    return ["Months 1–6", "Months 7–12", "Months 13–18", "Months 19–24"]


# ---------------- Agent 4: Curriculum & CV Placement Architect ----------------
def cost_of(cost: str | None) -> int:
    """Upfront cost estimate: max number in the string; monthly subscriptions count as ~2 months."""
    if not cost:
        return 0
    nums = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", cost)]
    if not nums:
        return 0
    return max(nums) * (2 if "/mo" in cost else 1)


def estimate_total(phases: list[Phase]) -> str:
    total = sum(cost_of(m.cost) for p in phases for m in p.milestones)
    return "Free" if total == 0 else f"~${total:,}"


def rank_resources(resources: list[dict], missing: list[str]) -> list[dict]:
    ml = " ".join(missing).lower()
    return sorted(resources, key=lambda r: -sum(1 for t in r.get("tags", []) if t in ml))


def rank_ideas(ideas: list[tuple[str, str]], missing: list[str], role: str) -> list[tuple[str, str]]:
    """Project ideas for the role's area, most relevant first: ones that mention the missing skills or the role itself.

    Ideas are kept per career area, so without this a Data Engineer would be offered the same first project as a
    Data Scientist."""
    terms = {k.split(" (")[0].split(" / ")[0].lower() for k in missing}
    terms |= {w for w in re.findall(r"[a-z]+", role.lower()) if len(w) > 3}

    def score(idea: tuple[str, str]) -> int:
        text = " ".join(idea).lower()
        return sum(1 for t in terms if re.search(r"(?<![a-z0-9])" + re.escape(t) + r"(?![a-z0-9])", text))

    return sorted(ideas, key=lambda idea: -score(idea))


def resource_milestone(r: dict, skills: list[str], deliverable: str | None = None) -> Milestone:
    """A milestone for a course, certificate or community from the curated resource list."""
    return Milestone(
        type=r["type"],
        title=r["title"],
        provider=r["provider"],
        cost=r["cost"],
        url=r["url"],
        deliverable=deliverable,
        skills_gained=skills,
    )


def deterministic_phases(profile: CVProfile, gap: GapAnalysis, prefs: Preferences, frames: list[str]) -> list[Phase]:
    domain = domain_of(prefs.target_track)
    role_short = prefs.target_track.split(" (")[0]
    budget = budget_value(prefs.budget)
    style = prefs.learning_style
    missing = [k.keyword for k in gap.keywords if not k.on_cv] or [k.keyword for k in gap.keywords]
    pool = rank_resources(RESOURCES[domain], missing)
    courses = [r for r in pool if r["type"] == "Course"]
    certs = [r for r in pool if r["type"] == "Certification"]
    community = [r for r in pool if r["type"] in ("Open Source", "Community / Event")]
    ideas = rank_ideas(PROJECT_IDEAS[domain], missing, prefs.target_track)
    chunks = [missing[i :: len(frames)] for i in range(len(frames))]
    themes = [
        "Build your foundations",
        "Go deeper with real projects",
        "Prove it with production-grade work",
        "Stand out and land the role",
    ]
    spent, used, phases = 0, set(), []

    def take(items: list[dict], k: int) -> list[dict]:
        nonlocal spent
        picked = []
        for r in items:
            if len(picked) == k:
                break
            c = cost_of(r["cost"])
            if r["title"] in used or spent + c > budget:
                continue
            picked.append(r)
            used.add(r["title"])
            spent += c
        return picked

    n_courses = 1 if style == "Learn by building" else 2 if style == "Guided courses" else 1
    n_projects = 2 if style == "Learn by building" else 1
    for i, frame in enumerate(frames):
        kws = chunks[i][:4] or missing[:3]
        ms: list[Milestone] = []
        for c in take(courses, n_courses):
            ms.append(resource_milestone(c, kws[:3]))
        for j in range(n_projects):
            idea, deliverable = ideas[(i * n_projects + j) % len(ideas)]
            ms.append(Milestone(type="Hands-On Project", title=idea, deliverable=deliverable, skills_gained=kws))
        if i >= len(frames) // 2 - (1 if style == "Guided courses" else 0):
            for c in take(certs, 1):
                ms.append(resource_milestone(c, kws[:2]))
        for o in take(community, 1):
            ms.append(resource_milestone(o, kws[-2:], deliverable="Merged contribution or event participation"))
        end = frame.split("–")[-1]
        last = i == len(frames) - 1
        phases.append(
            Phase(
                phase_number=i + 1,
                timeframe=frame,
                theme=themes[i % len(themes)],
                milestones=ms,
                cv_injection_guide=CVInjectionGuide(
                    unlock_at=f"End of month {end}",
                    target_section="Summary & Experience" if last else ("Projects" if i == 0 else "Projects & Skills"),
                    keywords_to_add=kws,
                    actionable_advice=(
                        f"Rewrite your headline as '{prefs.target_level} {role_short}' and open your summary with your two strongest new projects. "
                        "Reorder skills so the most in-demand ones come first."
                        if last
                        else f"Add a '{role_short} Projects' section above older work. Describe this phase's project in one line: "
                        f"what you built, the tools ({', '.join(kws[:2])}), and a number that shows impact (users, speed, accuracy, time saved). "
                        "Add the new keywords to your skills list."
                    ),
                ),
            )
        )
    return phases


def check_llm_plan(phases: list[Phase], frames: list[str], budget: int, known_urls: set[str]) -> str | None:
    """Problems that make an LLM-written plan unusable, or None. Unknown links are removed rather than rejected."""
    if len(phases) != len(frames):
        return f"expected {len(frames)} phases, got {len(phases)}"
    total = sum(cost_of(m.cost) for p in phases for m in p.milestones)
    if total > budget:
        return f"plan costs ${total:,}, over the ${budget:,} budget"
    for m in (m for p in phases for m in p.milestones):
        if m.url and m.url not in known_urls:
            m.url = None
    return None


async def agent4_curriculum(profile: CVProfile, gap: GapAnalysis, prefs: Preferences, frames: list[str]) -> tuple[list[Phase], str]:
    missing = [k.keyword for k in gap.keywords if not k.on_cv][:6]
    year = date.today().year
    live = await tavily_resources(
        [f"best {k} course or certification {year}" for k in missing[:3]]
        + [f"{prefs.target_track} open source project good first issue", f"{prefs.target_track} hackathon {year}"]
    )
    source = "live" if live else "cached"
    if llm_model():
        try:
            domain = domain_of(prefs.target_track)
            out = await run_agent(
                PhasesOut,
                "You are a Curriculum & CV Placement Architect writing for the candidate directly, in warm, plain language. "
                "Produce exactly one phase per timeframe given. Each phase: a short motivating theme, 3-4 milestones mixing "
                "Course / Certification / Hands-On Project / Open Source / Community / Event, foundations first. ONLY use URLs from "
                "the provided resource lists; if none fits, omit url. Keep the TOTAL cost of all milestones within the budget. "
                "Match the learning style ('Learn by building' = more projects, 'Guided courses' = more courses/certificates). "
                "Every phase ends with a cv_injection_guide: unlock_at ('End of month N'), exact CV section, keywords to add, and "
                "concrete framing advice referencing that phase's project.",
                json.dumps(
                    {
                        "candidate": profile.model_dump(),
                        "target": f"{prefs.target_level} {prefs.target_track} at a {prefs.company_tier}",
                        "location": f"{prefs.city}, {prefs.country}",
                        "work_mode": prefs.work_mode,
                        "hours_per_week": prefs.hours_per_week,
                        "total_budget": prefs.budget,
                        "learning_style": prefs.learning_style,
                        "missing_keywords": [k.model_dump() for k in gap.keywords if not k.on_cv],
                        "timeframes": frames,
                        "live_resources": live,
                        "curated_resources": RESOURCES[domain],
                        "project_ideas": PROJECT_IDEAS[domain],
                    }
                ),
            )
            known_urls = {r["url"] for r in live + RESOURCES[domain] if r.get("url")}
            problem = check_llm_plan(out.phases, frames, budget_value(prefs.budget), known_urls)
            if problem is None:
                return out.phases, source
            log.warning("Curriculum architect's plan rejected (%s), using the offline version", problem)
        except Exception as e:  # noqa: BLE001
            log.warning("Curriculum architect failed, using the offline version: %r", e)
        record_fallback("curriculum")
    return deterministic_phases(profile, gap, prefs, frames), "cached"


# ---------------- Orchestrator (streamed events) ----------------
async def pace():
    """Offline mode is near-instant; pause briefly so each step is visible."""
    if not llm_model():
        await asyncio.sleep(float(os.getenv("OFFLINE_STEP_DELAY", "1.3")))


def postings_message(g_postings: list[JobPosting], l_postings: list[JobPosting], g_src: str, l_src: str) -> str:
    live = (len(g_postings) if g_src == "live" else 0) + (len(l_postings) if l_src == "live" else 0)
    if live == 0:
        return "No job-search key set, so using built-in market data for this role"
    if g_src == "live" and l_src == "live":
        return f"Read {live} live job postings"
    return f"Read {live} live job postings, plus built-in data where no live listings came back"


async def run_pipeline(cv_text: str, prefs: Preferences) -> AsyncIterator[dict]:
    _fallbacks.set([])  # a fresh list per run; each request runs in its own task, so its own context
    where = prefs.country if prefs.country == "Anywhere" or prefs.city.lower().startswith("remote") else prefs.city
    await pace()
    yield {"type": "step", "step": 1, "status": "running", "message": "Reading your experience"}
    profile = await agent1_profile(cv_text)
    yield {"type": "step", "step": 1, "status": "done", "message": f"Found {len(profile.skills)} skills you already have"}

    await pace()
    yield {"type": "step", "step": 2, "status": "running", "message": f"Checking what employers in {where} and worldwide want"}
    (g_jobs, g_src), (l_jobs, l_src) = await asyncio.gather(
        global_jobs(prefs.target_track, prefs.target_level), local_jobs(prefs.target_track, prefs.target_level, prefs.country, prefs.city)
    )
    g_postings, l_postings = await asyncio.gather(agent2_scout(g_jobs, prefs, "Global"), agent2_scout(l_jobs, prefs, "Local"))
    yield {"type": "step", "step": 2, "status": "done", "message": postings_message(g_postings, l_postings, g_src, l_src)}

    await pace()
    yield {"type": "step", "step": 3, "status": "running", "message": "Comparing your skills with the market"}
    gap = await agent3_gap(profile, g_postings + l_postings, prefs)
    months, why = compute_timeline(profile, gap, prefs)
    frames = phase_frames(months)
    have = [k.keyword for k in gap.keywords if k.on_cv]
    need = [k.keyword for k in gap.keywords if not k.on_cv]
    yield {"type": "step", "step": 3, "status": "done", "message": f"You already have {len(have)} of the top skills"}

    await pace()
    yield {"type": "step", "step": 4, "status": "running", "message": "Putting together your personal plan"}
    phases, r_src = await agent4_curriculum(profile, gap, prefs, frames)
    yield {"type": "step", "step": 4, "status": "done", "message": "Your plan is ready"}

    rationale = (
        f"We've planned {months} months because {why}. "
        + (f"You're already strong in {', '.join(have[:3])}, which gives you a head start. " if have else "")
        + (f"Your biggest opportunities are {', '.join(need[:3])}." if need else "You already match most of what employers ask for.")
    )
    roadmap = Roadmap(
        summary=Summary(
            current_profile=f"{profile.inferred_level} {profile.current_title}",
            target_profile=f"{prefs.target_level} {prefs.target_track}",
            roadmap_duration=f"{months} months",
            rationale=rationale,
            jobs_analyzed=JobsAnalyzed(global_=len(g_postings), local=len(l_postings)),
            top_market_keywords=gap.keywords,
            estimated_cost=estimate_total(phases),
            skills_matched=len(have),
            data_sources={
                "global_jobs": g_src,
                "local_jobs": l_src,
                "resources": r_src,
                "llm": llm_model() or "offline",
                # agents that fell back to the offline version this run, e.g. after a timeout or provider error
                "llm_fallbacks": ", ".join(_fallbacks.get() or []) or "none",
            },
        ),
        phases=phases,
    )
    yield {"type": "result", "data": roadmap.model_dump(by_alias=True)}
