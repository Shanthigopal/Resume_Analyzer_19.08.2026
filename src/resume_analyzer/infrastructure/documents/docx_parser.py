"""DOCX document adapter."""


class DocxParser:
    """Extract bounded text from DOCX bytes."""

    def extract_text(self, content: bytes, filename: str) -> str:
        del content, filename
        raise NotImplementedError
