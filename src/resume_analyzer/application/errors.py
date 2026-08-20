"""Stable errors translated into safe presentation messages."""


class ApplicationError(Exception):
    """Base class for expected, user-safe application failures."""


class InvalidUploadError(ApplicationError):
    """The uploaded document is unsupported, unsafe, or unreadable."""


class ConsentRequiredError(ApplicationError):
    """The user has not granted consent for resume processing."""


class AuthorizationError(ApplicationError):
    """The current actor cannot access the requested resource."""


class AIContractError(ApplicationError):
    """The AI provider response failed schema or policy validation."""


class AIProviderError(ApplicationError):
    """The AI provider failed or could not be reached."""


class ConfigurationError(ApplicationError):
    """Required runtime configuration is missing or invalid."""
