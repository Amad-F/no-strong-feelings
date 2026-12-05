"""Live job + learning-resource search (SerpApi, Adzuna, Tavily) with cached fallback.

Each market (global, local) is either fully live or fully built-in: if any live postings come back, only those
are used, so the skill frequencies in the plan are never a mix of real adverts and generated ones."""

import asyncio
import logging
import os

import httpx

from .fixtures import synthetic_jobs

log = logging.getLogger(__name__)

TIMEOUT = httpx.Timeout(12.0)

ADZUNA_CC = {
    "united kingdom": "gb",
    "uk": "gb",
    "usa": "us",
    "united states": "us",
    "united states of america": "us",
    "germany": "de",
    "france": "fr",
    "australia": "au",
    "canada": "ca",
    "india": "in",
    "netherlands": "nl",
    "poland": "pl",
    "singapore": "sg",
    "south africa": "za",
    "austria": "at",
    "belgium": "be",
    "brazil": "br",
    "switzerland": "ch",
    "spain": "es",
    "italy": "it",
    "mexico": "mx",
    "new zealand": "nz",
}


async def _serpapi_jobs(client: httpx.AsyncClient, query: str, location: str | None, pages: int = 1) -> list[dict]:
    key = os.getenv("SERPAPI_API_KEY")
    if not key:
        return []
    out, token = [], None
    for _ in range(pages):
        params = {"engine": "google_jobs", "q": query, "api_key": key, "hl": "en"}
        if location:
            params["location"] = location
        if token:
            params["next_page_token"] = token
        r = await client.get("https://serpapi.com/search.json", params=params)
        r.raise_for_status()
        data = r.json()
        for j in data.get("jobs_results", []):
            link = (j.get("apply_options") or [{}])[0].get("link", "") or j.get("share_link", "")
            out.append(
                {
                    "title": j.get("title", ""),
                    "company": j.get("company_name", ""),
                    "location": j.get("location", ""),
                    "description": (j.get("description") or "")[:3000],
                    "url": link,
                    "source": "SerpApi/Google Jobs",
                }
            )
        token = (data.get("serpapi_pagination") or {}).get("next_page_token")
        if not token:
            break
    return out


async def _adzuna_jobs(client: httpx.AsyncClient, query: str, country: str, where: str = "", n: int = 10) -> list[dict]:
    app_id, app_key = os.getenv("ADZUNA_APP_ID"), os.getenv("ADZUNA_APP_KEY")
    cc = ADZUNA_CC.get(country.strip().lower())
    if not (app_id and app_key and cc):
        return []
    params = {"app_id": app_id, "app_key": app_key, "results_per_page": n, "what": query, "content-type": "application/json"}
    if where:
        params["where"] = where
    r = await client.get(f"https://api.adzuna.com/v1/api/jobs/{cc}/search/1", params=params)
    r.raise_for_status()
    return [
        {
            "title": j.get("title", ""),
            "company": (j.get("company") or {}).get("display_name", ""),
            "location": (j.get("location") or {}).get("display_name", ""),
            "description": (j.get("description") or "")[:3000],
            "url": j.get("redirect_url", ""),
            "source": "Adzuna",
        }
        for j in r.json().get("results", [])
    ]


async def _safe(coro):
    try:
        return await coro
    except Exception as e:  # noqa: BLE001 — any API failure falls back to cache
        log.warning("Live search failed, using cached data: %r", e)
        return []


def _dedupe(jobs: list[dict]) -> list[dict]:
    seen, out = set(), []
    for j in jobs:
        k = (j["title"].lower(), j["company"].lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


async def global_jobs(track: str, level: str, n: int = 20) -> tuple[list[dict], str]:
    q = f"{level} {track}".replace("Entry / Graduate", "Graduate")
    async with httpx.AsyncClient(timeout=TIMEOUT) as c:
        results = await asyncio.gather(
            _safe(_serpapi_jobs(c, f"{q} remote", None, pages=1)),
            _safe(_adzuna_jobs(c, q, "usa", n=10)),
            _safe(_adzuna_jobs(c, q, "united kingdom", n=10)),
        )
    jobs = _dedupe([j for r in results for j in r])[:n]
    if jobs:
        # Live postings are never topped up with built-in ones, so skill frequencies come from real adverts only.
        return jobs, "live"
    return synthetic_jobs(track, level, "", "Remote / Global", n, seed=len(track) * 7 + len(level)), "cached"


async def local_jobs(track: str, level: str, country: str, city: str, n: int = 10) -> tuple[list[dict], str]:
    q = f"{level} {track}".replace("Entry / Graduate", "Graduate")
    anywhere = country == "Anywhere" or city.lower().startswith("remote")
    loc = country if city.lower().startswith("remote") else f"{city}, {country}" if city else country
    async with httpx.AsyncClient(timeout=TIMEOUT) as c:
        if country == "Anywhere":
            calls = [_serpapi_jobs(c, f"{q} remote", None)]
        else:
            calls = [
                _serpapi_jobs(c, f"{q} remote" if anywhere else q, loc),
                _adzuna_jobs(c, q, country, where="" if anywhere else city, n=10),
            ]
        results = await asyncio.gather(*[_safe(x) for x in calls])
    jobs = _dedupe([j for r in results for j in r])[:n]
    if jobs:
        return jobs, "live"
    label = "Remote" if country == "Anywhere" else (f"{country} (Remote)" if anywhere else loc)
    country_for_cache = "" if country == "Anywhere" else country
    return synthetic_jobs(track, level, country_for_cache, label, n, seed=len(loc) * 13 + len(track)), "cached"


async def tavily_resources(queries: list[str]) -> list[dict]:
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        return []

    async def one(c: httpx.AsyncClient, q: str):
        r = await c.post("https://api.tavily.com/search", json={"api_key": key, "query": q, "max_results": 4, "search_depth": "basic"})
        r.raise_for_status()
        return [
            {"query": q, "title": x.get("title"), "url": x.get("url"), "snippet": (x.get("content") or "")[:300]}
            for x in r.json().get("results", [])
        ]

    async with httpx.AsyncClient(timeout=TIMEOUT) as c:
        res = await asyncio.gather(*[_safe(one(c, q)) for q in queries])
    return [x for r in res for x in r]
