"""Document adapter tests for supported formats and safety limits."""

from io import BytesIO

import pytest
from docx import Document

from resume_analyzer.application.errors import InvalidUploadError
from resume_analyzer.infrastructure.documents.docx_parser import DocxParser


def _docx_bytes(text: str) -> bytes:
    document = Document()
    document.add_paragraph(text)
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def test_docx_parser_extracts_paragraph_text() -> None:
    assert DocxParser().extract_text(_docx_bytes("Python and SQL"), "resume.docx") == (
        "Python and SQL"
    )


def test_docx_parser_rejects_oversized_text() -> None:
    with pytest.raises(InvalidUploadError, match="25,000"):
        DocxParser().extract_text(_docx_bytes("A" * 25_001), "resume.docx")


def test_docx_parser_rejects_wrong_extension() -> None:
    with pytest.raises(InvalidUploadError):
        DocxParser().extract_text(_docx_bytes("Resume"), "resume.txt")