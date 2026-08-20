"""PDF document adapter."""


class PdfParser:
    """Extract bounded text from PDF bytes."""

    def extract_text(self, content: bytes, filename: str) -> str:
        del content, filename
        raise NotImplementedError
