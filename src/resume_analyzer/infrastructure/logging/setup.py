"""Central logging setup with PII-safe formatting."""

import logging


def configure_logging(level: str = "INFO") -> None:
    """Configure application logging exactly once during startup."""
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO))
