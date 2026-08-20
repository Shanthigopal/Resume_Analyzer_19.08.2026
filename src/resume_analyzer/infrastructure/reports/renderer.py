"""Accessible analysis report rendering adapter."""


class ReportRenderer:
    """Render a validated report model into an export format."""

    def render(self, report: object) -> bytes:
        del report
        raise NotImplementedError
