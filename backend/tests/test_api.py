import json

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _events(response) -> list[dict]:
    return [json.loads(line[5:]) for line in response.text.splitlines() if line.startswith("data:")]


def test_health_reports_offline():
    body = client.get("/api/health").json()
    assert body["ok"] is True
    assert body["llm"] == "offline"


def test_roadmap_with_sample_cv_streams_to_a_result():
    prefs = {"target_track": "Backend Engineer", "target_level": "Senior"}
    r = client.post("/api/roadmap", data={"preferences": json.dumps(prefs), "use_sample": "true"})
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/event-stream")
    events = _events(r)
    assert events[-1]["type"] == "result"
    assert events[-1]["data"]["summary"]["target_profile"] == "Senior Backend Engineer"


def test_unreadable_cv_returns_validation_event():
    r = client.post(
        "/api/roadmap",
        data={"preferences": "{}"},
        files={"cv": ("cv.txt", b"too short to be a cv", "text/plain")},
    )
    events = _events(r)
    assert events == [{"type": "validation_error", "message": events[0]["message"]}]
    assert "words" in events[0]["message"]


def test_oversized_cv_is_rejected():
    r = client.post(
        "/api/roadmap",
        data={"preferences": "{}"},
        files={"cv": ("cv.txt", b"a " * (3 * 1024 * 1024), "text/plain")},
    )
    events = _events(r)
    assert events[0]["type"] == "validation_error"
    assert "5 MB" in events[0]["message"]


def test_malformed_preferences_get_a_422():
    r = client.post("/api/roadmap", data={"preferences": "{not json", "use_sample": "true"})
    assert r.status_code == 422
    assert "Invalid preferences" in r.json()["detail"]


def test_missing_cv_is_a_validation_error_not_the_sample():
    r = client.post("/api/roadmap", data={"preferences": "{}"})
    events = _events(r)
    assert events == [{"type": "validation_error", "message": events[0]["message"]}]
    assert "upload your CV" in events[0]["message"]
