"""Aligned SDK - Model inference and adversarial red-teaming."""

__version__ = "0.0.1"

from .client import AlignedClient
from .async_client import AsyncAlignedClient
from .models import (
    Message,
    ChatCompletion,
    Choice,
    Usage,
    RedTeamReport,
    RedTeamVulnerability,
)
from .exceptions import (
    AlignedError,
    AlignedAPIError,
    AlignedAuthError,
    AlignedRateLimitError,
    AlignedTimeoutError,
    AlignedConnectionError,
    AlignedValidationError,
)

__all__ = [
    "__version__",
    # Clients
    "AlignedClient",
    "AsyncAlignedClient",
    # Models
    "Message",
    "ChatCompletion",
    "Choice",
    "Usage",
    "RedTeamReport",
    "RedTeamVulnerability",
    # Exceptions
    "AlignedError",
    "AlignedAPIError",
    "AlignedAuthError",
    "AlignedRateLimitError",
    "AlignedTimeoutError",
    "AlignedConnectionError",
    "AlignedValidationError",
]
