"""PDF document adapter with bounded text extraction."""

from io import BytesIO

from pypdf import PdfReader

from resume_analyzer.application.errors import InvalidUploadError

MAX_EXTRACTED_CHARACTERS = 25_000


class PdfParser:
    """Extract bounded text from PDF bytes."""

    def extract_text(self, content: bytes, filename: str) -> str:
        if not filename.casefold().endswith(".pdf"):
            raise InvalidUploadError("Only PDF documents are supported by this parser.")
        try:
            text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(content)).pages)
        except Exception as error:
            raise InvalidUploadError("The PDF could not be read.") from error
        text = text.strip()
        if not text:
            raise InvalidUploadError("The PDF did not contain readable text.")
        if len(text) > MAX_EXTRACTED_CHARACTERS:
            raise InvalidUploadError(
                f"Extracted resume text must not exceed {MAX_EXTRACTED_CHARACTERS:,} characters."
            )
        return text
