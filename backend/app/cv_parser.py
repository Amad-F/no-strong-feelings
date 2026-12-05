"""CV text extraction (in memory only) and a quick check that the text looks like a CV."""

import io
import re

from docx import Document

from .fixtures import SKILL_LEXICON

SAMPLE_CV = """Alex Morgan — Software Engineer
Manchester, United Kingdom | github.com/alexmorgan

SUMMARY
Backend-leaning software engineer with 3 years of experience building Python APIs and data pipelines.
Comfortable with cloud deployments and ML prototypes.

EXPERIENCE
Software Engineer — Finch Analytics (2023–Present)
- Built REST APIs in Python (FastAPI, Flask) serving 2M requests/day with PostgreSQL and Redis.
- Containerised services with Docker and deployed to AWS (EC2, S3, Lambda) via GitHub Actions CI/CD.
- Prototyped a PyTorch text-classification model for support-ticket routing (88% accuracy).

Junior Developer — Brightline Digital (2021–2023)
- Developed internal tools in JavaScript, React and Node.js.
- Wrote SQL reporting queries and automated Excel exports with Pandas.

SKILLS
Python, FastAPI, Flask, PostgreSQL, Redis, Docker, AWS, Linux, Git, GitHub Actions, REST APIs,
PyTorch, Pandas, JavaScript, React, Node.js, SQL

EDUCATION
BSc Computer Science — University of Manchester (2021)
"""


class CVValidationError(Exception):
    pass


def extract_text(filename: str, data: bytes) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        try:
            return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
        except Exception as e:  # noqa: BLE001 — pypdf raises several error types on damaged or encrypted files
            raise CVValidationError("That PDF couldn't be opened. If it's password-protected, export an unprotected copy.") from e
    if name.endswith(".docx"):
        try:
            doc = Document(io.BytesIO(data))
        except Exception as e:  # noqa: BLE001 — not a zip, or a zip without a Word document inside
            raise CVValidationError("That Word file couldn't be opened. Try saving it again as .docx or exporting a PDF.") from e
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    if name.endswith(".txt") or name.endswith(".md"):
        return data.decode("utf-8", errors="ignore")
    raise CVValidationError("Unsupported file type. Please upload a PDF or DOCX.")


def detect_skills(text: str) -> list[str]:
    low = text.lower()
    found = []
    for skill in SKILL_LEXICON:
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, low):
            found.append(skill)
    return found


def validate(text: str) -> None:
    words = len(text.split())
    if words < 100:
        raise CVValidationError(
            f"Only {words} words could be read from your CV. It may be a scanned/image-only PDF. "
            "Export a text-based PDF from Word/Google Docs (File → Download → PDF) or upload the DOCX."
        )
    if not detect_skills(text):
        raise CVValidationError(
            "We couldn't find any recognisable technical skills or roles. Add a 'Skills' section listing "
            "your languages, frameworks and tools (e.g. Python, React, AWS) and try again."
        )
