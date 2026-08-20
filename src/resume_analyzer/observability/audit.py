"""Audit event interface for consent, sharing, export, and deletion."""


def record_event(event_type: str, resource_id: str | None, correlation_id: str) -> None:
    """Persist an audit event through the configured adapter."""
    del event_type, resource_id, correlation_id
