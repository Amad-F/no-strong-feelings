"""FastAPI entry point. CVs are parsed for the request and never stored."""

import json
import logging
import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, Form, HTTPException, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import Response, StreamingResponse  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from .calendar_export import roadmap_to_ics  # noqa: E402
from .cv_parser import SAMPLE_CV, CVValidationError, extract_text, validate  # noqa: E402
from .pipeline import llm_model, run_pipeline  # noqa: E402
from .schemas import CalendarRequest, Preferences  # noqa: E402

log = logging.getLogger(__name__)

MAX_CV_BYTES = 5 * 1024 * 1024

app = FastAPI(title="No Strong Feelings API")
# An empty CORS_ORIGINS (as in .env.example) means the default, not "no origins at all"
CORS_ORIGINS = [o.strip() for o in (os.getenv("CORS_ORIGINS") or "*").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "llm": llm_model() or "offline",
        "serpapi": bool(os.getenv("SERPAPI_API_KEY")),
        "adzuna": bool(os.getenv("ADZUNA_APP_ID")),
        "tavily": bool(os.getenv("TAVILY_API_KEY")),
    }


def sse(obj: dict) -> str:
    return f"data: {json.dumps(obj)}\n\n"


@app.post("/api/roadmap")
async def roadmap(preferences: str = Form(...), use_sample: bool = Form(False), cv: UploadFile | None = File(None)):
    try:
        prefs = Preferences.model_validate_json(preferences)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=f"Invalid preferences: {e.errors()[0]['msg']}") from e
    try:
        if use_sample:
            text = SAMPLE_CV
        elif cv is None:
            raise CVValidationError("Please upload your CV (PDF or DOCX), or try the example CV.")
        else:
            data = await cv.read(MAX_CV_BYTES + 1)
            if len(data) > MAX_CV_BYTES:
                raise CVValidationError("That file is over 5 MB. A CV is usually well under 1 MB, so try exporting it again.")
            text = extract_text(cv.filename or "", data)
        validate(text)
    except CVValidationError as e:
        msg = str(e)

        async def err():
            yield sse({"type": "validation_error", "message": msg})

        return StreamingResponse(err(), media_type="text/event-stream")

    async def stream():
        try:
            async for event in run_pipeline(text, prefs):
                yield sse(event)
        except Exception:  # noqa: BLE001
            log.exception("Roadmap pipeline failed")
            yield sse({"type": "error", "message": "Something went wrong while building your plan. Please try again."})

    return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.post("/api/calendar")
def calendar(req: CalendarRequest):
    """Download the plan as an .ics file: phase kick-offs, milestone target dates and CV-update reminders."""
    ics = roadmap_to_ics(req.roadmap, req.start)
    return Response(
        ics, media_type="text/calendar; charset=utf-8", headers={"Content-Disposition": 'attachment; filename="career-roadmap.ics"'}
    )
