import io
from pathlib import Path

import docx
import pytest

from app.cv_parser import SAMPLE_CV, CVValidationError, detect_skills, extract_text, validate


def test_sample_cv_passes_validation():
    validate(SAMPLE_CV)


def test_detects_skills_with_word_boundaries():
    skills = detect_skills("Built APIs in Python and FastAPI, deployed on AWS with Docker. Some C++ and Go.")
    assert {"Python", "FastAPI", "AWS", "Docker", "C++", "Go"} <= set(skills)
    # "R" and "C" must not match inside other words
    assert "R" not in detect_skills("Responsible for reporting")
    assert "C" not in detect_skills("Customer care")


def test_short_text_is_rejected():
    with pytest.raises(CVValidationError, match="words"):
        validate("Python developer")


def test_text_without_skills_is_rejected():
    with pytest.raises(CVValidationError, match="skills"):
        validate("lorem ipsum dolor sit amet " * 30)


def test_reads_docx_including_tables():
    doc = docx.Document()
    doc.add_paragraph("Jane Doe — Data Analyst")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Skills"
    table.cell(0, 1).text = "SQL, Tableau"
    buf = io.BytesIO()
    doc.save(buf)
    text = extract_text("cv.docx", buf.getvalue())
    assert "Jane Doe" in text
    assert "Skills | SQL, Tableau" in text


def test_unsupported_file_type():
    with pytest.raises(CVValidationError, match="Unsupported"):
        extract_text("cv.png", b"\x89PNG")


DATA = Path(__file__).parent / "data"


def test_pdf_text_is_extracted():
    text = extract_text("cv.pdf", (DATA / "sample_cv.pdf").read_bytes())
    assert "Finch Analytics" in text
    validate(text)


def test_broken_pdf_gets_a_clear_message():
    with pytest.raises(CVValidationError, match="couldn't be opened"):
        extract_text("cv.pdf", b"not really a pdf")


def test_broken_docx_gets_a_clear_message():
    with pytest.raises(CVValidationError, match="Word file couldn't be opened"):
        extract_text("cv.docx", b"not really a word file")
