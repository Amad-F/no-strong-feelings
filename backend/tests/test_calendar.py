import json
import re
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.calendar_export import add_months, escape, fold, month_range, roadmap_to_ics
from app.cv_parser import SAMPLE_CV
from app.main import app
from app.pipeline import run_pipeline
from app.schemas import Preferences, Roadmap


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def roadmap() -> Roadmap:
    events = [e async for e in run_pipeline(SAMPLE_CV, Preferences(target_track="Data Engineer", target_level="Senior"))]
    return Roadmap.model_validate(events[-1]["data"])


@pytest.mark.parametrize(
    "start,months,expected",
    [
        (date(2026, 1, 31), 1, date(2026, 2, 28)),
        (date(2028, 1, 31), 1, date(2028, 2, 29)),
        (date(2026, 11, 15), 3, date(2027, 2, 15)),
        (date(2026, 5, 1), 0, date(2026, 5, 1)),
        (date(2026, 12, 1), 24, date(2028, 12, 1)),
    ],
)
def test_add_months(start, months, expected):
    assert add_months(start, months) == expected


def test_month_range_parses_en_dashes_and_falls_back():
    assert month_range("Months 4–6") == (4, 6)
    assert month_range("Months 19-24") == (19, 24)
    assert month_range("Month 2") == (2, 2)
    assert month_range("Soon") == (1, 3)


def test_escape_and_fold():
    assert escape("a,b;c\\d\ne") == r"a\,b\;c\\d\ne"
    folded = fold("DESCRIPTION:" + "ü" * 100)
    for part in folded.split("\r\n"):
        assert len(part.encode("utf-8")) <= 75
    assert folded.replace("\r\n ", "") == "DESCRIPTION:" + "ü" * 100


def unfold(ics: str) -> list[str]:
    return ics.replace("\r\n ", "").split("\r\n")


@pytest.mark.anyio
async def test_calendar_structure(roadmap):
    ics = roadmap_to_ics(roadmap, start=date(2027, 1, 10))
    assert ics.startswith("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n")
    assert ics.endswith("END:VCALENDAR\r\n")
    assert all(len(line.encode("utf-8")) <= 75 for line in ics.split("\r\n"))

    lines = unfold(ics)
    expected_events = sum(2 + len(p.milestones) for p in roadmap.phases)
    assert lines.count("BEGIN:VEVENT") == lines.count("END:VEVENT") == expected_events
    assert lines.count("BEGIN:VALARM") == len(roadmap.phases)  # one reminder per CV update
    uids = [line for line in lines if line.startswith("UID:")]
    assert len(uids) == len(set(uids)) == expected_events

    starts = [date.fromisoformat(re.sub(r"(\d{4})(\d{2})(\d{2})", r"\1-\2-\3", line.split(":")[1]))
              for line in lines if line.startswith("DTSTART")]  # fmt: skip
    assert min(starts) == date(2027, 1, 10)
    months = int(roadmap.summary.roadmap_duration.split()[0])
    assert max(starts) == add_months(date(2027, 1, 10), months) - __import__("datetime").timedelta(days=1)

    assert any(line.startswith("SUMMARY:Update your CV") for line in lines)
    assert any(line.startswith("SUMMARY:Phase 1:") for line in lines)


@pytest.mark.anyio
async def test_calendar_endpoint(roadmap):
    client = TestClient(app)
    body = {"roadmap": json.loads(roadmap.model_dump_json(by_alias=True)), "start": "2027-03-01"}
    r = client.post("/api/calendar", json=body)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/calendar")
    assert "career-roadmap.ics" in r.headers["content-disposition"]
    assert "DTSTART;VALUE=DATE:20270301" in r.text


def test_calendar_endpoint_rejects_garbage():
    assert TestClient(app).post("/api/calendar", json={"roadmap": {"nope": 1}}).status_code == 422
