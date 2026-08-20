"""Metrics interface kept independent from a metrics vendor."""


def record_duration(event: str, duration_ms: float) -> None:
    """Record a privacy-safe timing metric."""
    del event, duration_ms
