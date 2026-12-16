"""Exception hierarchy for aligned-sdk."""


class AlignedError(Exception):
    """Base exception for all Aligned SDK errors."""
    pass


class AlignedAPIError(AlignedError):
    """General API error from Aligned service."""

    def __init__(self, message: str, status_code: int | None = None, response_body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class AlignedAuthError(AlignedAPIError):
    """Authentication failed - missing or invalid API key."""
    pass


class AlignedRateLimitError(AlignedAPIError):
    """Rate limit exceeded."""
    pass


class AlignedTimeoutError(AlignedAPIError):
    """Request timeout."""
    pass


class AlignedConnectionError(AlignedError):
    """Network connection error."""
    pass


class AlignedValidationError(AlignedError):
    """Input validation error."""
    pass
