"""DOCX document adapter with bounded text extraction."""

from io import BytesIO

from docx import Document

from resume_analyzer.application.errors import InvalidUploadError

MAX_EXTRACTED_CHARACTERS = 25_000


class DocxParser:
    """Extract bounded text from DOCX bytes."""

    def extract_text(self, content: bytes, filename: str) -> str:
        if not filename.casefold().endswith(".docx"):
            raise InvalidUploadError("Only DOCX documents are supported by this parser.")
        try:
            document = Document(BytesIO(content))
            text = "\n".join(paragraph.text for paragraph in document.paragraphs).strip()
        except Exception as error:
            raise InvalidUploadError("The DOCX document could not be read.") from error
        if not text:
            raise InvalidUploadError("The DOCX document did not contain readable text.")
        if len(text) > MAX_EXTRACTED_CHARACTERS:
            raise InvalidUploadError(
                f"Extracted resume text must not exceed {MAX_EXTRACTED_CHARACTERS:,} characters."
            )
        return text
