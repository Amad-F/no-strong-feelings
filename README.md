# No Strong Feelings

[![CI](https://github.com/Amad-F/no-strong-feelings/actions/workflows/ci.yml/badge.svg)](https://github.com/Amad-F/no-strong-feelings/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11-blue)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![License](https://img.shields.io/badge/license-MIT-green)

**Your next tech role, mapped out.** Upload your CV, pick the role you want, and get a phased plan built from what employers are actually asking for right now.

I built this solo at Sudoblark's "LLMs in the SDLC" hackathon in November 2026. The version I submitted on the day sits in the event's shared repository ([`owenl-hk/sdlc-hackathon`](https://github.com/owenl-hk/sdlc-hackathon/tree/main/Hackathon%202)). It was committed there by the event member who hosted that repository, which is why those commits show his name rather than mine. This repo is where I've carried on since. Comparing the two shows what came after the event: the calendar export, the market scouts as a typed agent, the backend test suite, CI and the Docker build check.

The plan shows:

- **What employers want** for the target role, in your city and worldwide, ranked by how often each skill appears in job postings
- **What you already have**, and which gaps are worth closing first
- **A 6, 12 or 24 month plan** of courses, certificates, projects, open-source work and communities, sized to your budget, weekly hours and learning style
- **When and how to update your CV**: at the end of each phase, which section to change, which keywords to add and how to describe the new work
- **Add to calendar**: download the plan as an `.ics` file with phase start dates, a target date for every milestone and a reminder to update your CV at the end of each phase. Works with Google Calendar, Outlook and Apple Calendar
- **Progress tracking**: tick items off (saved in the browser) and save the whole plan as a PDF

It works with **no API keys at all**, using built-in market and course data. Each key you add switches one part to live data.

## How it works

```mermaid
flowchart LR
    CV[CV upload<br/>PDF / DOCX] --> A1[1. CV Profiler<br/>role, level, skills]
    P[Preferences] --> A2
    A1 --> A2[2. Market scouts<br/>requirements per posting,<br/>global + local in parallel]
    A2 --> A3[3. Gap & timeline<br/>skill frequency, what's missing,<br/>6 / 12 / 24 months]
    A3 --> A4[4. Curriculum architect<br/>phases, milestones,<br/>CV update guide]
    A4 --> R[Roadmap]
    S[(SerpApi · Adzuna · Tavily)] -. live data .-> A2
    S -.-> A4
    F[(Built-in fallback data)] -.-> A2
    F -.-> A4
```

The backend streams each step to the browser over server-sent events, so the user watches the plan being built instead of staring at a spinner for 30 seconds.

A few decisions worth explaining:

- **Every agent returns a typed Pydantic model.** The agents are built with [Pydantic AI](https://ai.pydantic.dev/), so output is validated against a schema and retried on a bad response instead of being parsed out of free text. The market scouts, for example, turn each job advert into a `JobPosting` with a clean list of requirements, and the gap analysis counts those lists rather than re-reading raw descriptions. The same schemas define the JSON contract with the frontend.
- **Everything degrades gracefully.** Each agent has a deterministic fallback. No LLM key, a timeout, a provider error or a missing search key all still produce a complete plan. The summary records which parts used live data and which used built-in data, and which agents fell back to their offline version during the run (`data_sources.llm_fallbacks`), so a provider outage shows up in the output instead of passing silently.
- **Live and built-in job data are never mixed.** With a job-search key, the skill frequencies come only from the live postings that came back, even if there are fewer than requested. Without one, the plan uses built-in market data for the role and says so on screen.
- **The timeline is calculated, not guessed.** Plan length comes from the level jump, the number of high-frequency skills missing from the CV, whether it's a change of field, and the hours available per week. The user gets a plain-language reason ("we've planned 12 months because you're moving into a new field...").
- **The budget is a hard limit.** The offline planner never picks resources that add up to more than the chosen budget. The LLM is told the budget too, and a plan that goes over it is thrown away and replaced by the offline one. Monthly subscriptions are costed as two months.
- **Links have to come from somewhere real.** A link in the LLM's plan is kept only if it came from the live search results or the curated resource list; anything else is removed.
- **Years-of-experience requirements are ignored** when extracting skills, because they can't be closed by learning anything.
- **The plan goes into your calendar.** `/api/calendar` turns a roadmap into an iCalendar file (written by hand against RFC 5545, with line folding and escaping) so the plan becomes dates in a calendar you already check instead of a PDF nobody opens again.
- **CVs aren't stored.** The text is extracted for the request and then discarded, and the app rejects scanned image-only PDFs with a clear message rather than producing a plan from empty text.

## Running it

### With Docker

```bash
cp backend/.env.example backend/.env   # optional: add API keys
docker compose up --build
```

Frontend on http://localhost:3000, API on http://localhost:8000.

### Without Docker

Python 3.11+ and Node.js 20+.

```bash
# backend
cd backend
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # optional
uvicorn app.main:app --reload --port 8000
```

```bash
# frontend, in a second terminal
cd frontend
npm install
npm run dev
```

If the API isn't on `localhost:8000`, set `NEXT_PUBLIC_API_URL` before starting the frontend.

To check the pipeline without the UI:

```bash
curl -N -X POST http://localhost:8000/api/roadmap -F "preferences={}" -F "use_sample=true"
```

You should see `data: {...}` lines for each step, ending with `"type": "result"`.

## Configuration

All keys are optional and go in `backend/.env`.

| Setting | What it does |
|---|---|
| `LLM_MODEL` | `provider:model`, e.g. `anthropic:claude-sonnet-5-5`, `openai:gpt-5`, `google-gla:gemini-2.5-flash`, `groq:llama-3.3-70b-versatile`. Empty means offline mode. |
| `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY` | Key for whichever provider `LLM_MODEL` uses. `OPENAI_BASE_URL` is honoured for OpenAI-compatible gateways. |
| `SERPAPI_API_KEY` | Live Google Jobs listings (covers LinkedIn, Indeed, Glassdoor and others). |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | More live listings for the UK, US, most of Europe, India, Australia and others. |
| `TAVILY_API_KEY` | Live search for current courses, certificates and events. |
| `DEMO_OFFLINE` | `true` forces the built-in pipeline even when keys are set. |
| `LLM_TIMEOUT` | Seconds before an LLM call falls back to the built-in logic (default 60). |
| `CORS_ORIGINS` | Comma-separated origins allowed to call the API (default `*`). |

`GET /api/health` shows which model and data sources are active.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
ruff check .
pytest
```

60 backend tests plus a TypeScript type check of the frontend. CI runs both on every push, and also builds the Docker images and checks that the API container produces a plan. None of the tests need an API key: the offline tests switch the LLM off, and `test_agents.py` runs the four agents against Pydantic AI's `FunctionModel`.

| File | Tests | Covers |
|---|---|---|
| `test_pipeline.py` | 22 | the offline pipeline end to end for four role, budget and learning-style combinations (phase counts, budget never exceeded), a plan for every one of the 66 roles, timeline sizing, cost parsing, project ideas matched to the role, the built-in-data notice |
| `test_calendar.py` | 10 | month arithmetic (31 Jan + 1 month, leap years), iCalendar escaping and line folding, one reminder per phase, the endpoint |
| `test_cv_parser.py` | 9 | PDF and DOCX extraction (including tables), unreadable PDF and Word files, skill detection, rejecting files that aren't CVs |
| `test_agents.py` | 8 | all four agents feeding each other, postings the scout skips, a provider that fails, a model that times out, a plan over budget, made-up links, which agents fell back |
| `test_api.py` | 6 | streaming events, validation errors, a missing CV, oversized uploads, malformed preferences |
| `test_search.py` | 2 | live postings are never topped up with built-in ones |
| `test_taxonomy.py` | 3 | the frontend's option lists match the backend, every role has resources |

## Project layout

```
backend/
  app/
    main.py         API: /api/health, the streaming /api/roadmap and /api/calendar
    calendar_export.py  roadmap -> .ics with milestones and CV reminders
    pipeline.py     the four agents, their offline fallbacks, timeline sizing and orchestration
    search.py       SerpApi, Adzuna and Tavily clients with cached fallback
    cv_parser.py    PDF/DOCX extraction and validation
    schemas.py      Pydantic models shared by the agents and the frontend
    taxonomy.py     roles, levels, locations, budgets (single source of truth)
    fixtures.py     built-in market data, courses, certificates and project ideas
  tests/
frontend/
  app/page.tsx              three-step setup wizard
  components/Loading.tsx    live progress screen
  components/RoadmapView.tsx  the finished plan
  components/Select.tsx     searchable dropdown
  lib/taxonomy.json         generated from backend/app/taxonomy.py
```

## Adding roles, locations or resources

- **Roles, cities, budgets, learning styles:** edit `backend/app/taxonomy.py`, then run `python -m app.taxonomy` from `backend/` to regenerate the frontend copy. Add the role's key skills to `ROLE_BANK` in `fixtures.py` so offline mode knows what employers want.
- **Courses and certificates:** add `R(...)` entries to `RESOURCES` in `fixtures.py`. Tags are used to match them to skill gaps.
- **Local employers:** extend `COMPANIES_BY_COUNTRY` in `fixtures.py`.
- **Project ideas:** extend `PROJECT_IDEAS` in `fixtures.py`.

## License

MIT
