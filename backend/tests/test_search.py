"""Live job search: live postings are used on their own, never mixed with built-in ones."""

import pytest

from app import search


def fake_jobs(n: int, source: str) -> list[dict]:
    return [
        {"title": f"Data Engineer {i}", "company": f"Co {i}", "location": "Leeds", "description": "Spark", "url": "", "source": source}
        for i in range(n)
    ]


@pytest.mark.anyio
async def test_a_few_live_postings_are_not_topped_up_with_built_in_ones(monkeypatch):
    async def serpapi(client, query, location, pages=1):
        return fake_jobs(3, "SerpApi/Google Jobs")

    async def adzuna(client, query, country, where="", n=10):
        return []

    monkeypatch.setattr(search, "_serpapi_jobs", serpapi)
    monkeypatch.setattr(search, "_adzuna_jobs", adzuna)

    jobs, source = await search.global_jobs("Data Engineer", "Senior")
    assert source == "live"
    assert len(jobs) == 3
    assert all(j["source"] != "cached" for j in jobs)

    jobs, source = await search.local_jobs("Data Engineer", "Senior", "United Kingdom", "Leeds")
    assert source == "live"
    assert len(jobs) == 3


@pytest.mark.anyio
async def test_no_live_postings_means_fully_built_in():
    # conftest removes every search key, so nothing live comes back
    jobs, source = await search.global_jobs("Data Engineer", "Senior")
    assert source == "cached"
    assert len(jobs) == 20
    assert all(j["source"] == "cached" for j in jobs)
