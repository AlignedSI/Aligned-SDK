"""Synchronous AlignedClient."""
import os
import httpx

from .chat.completions import Completions
from .redteam.runner import RedTeamRunner
from .exceptions import AlignedValidationError


class AlignedClient:
    """Synchronous client for Aligned API.

    Example:
        >>> client = AlignedClient()
        >>> response = client.chat.completions.create(
        ...     model="aligned-1",
        ...     messages=[{"role": "user", "content": "Hello"}]
        ... )
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 60.0,
    ):
        """Initialize Aligned client.

        Args:
            api_key: API key (defaults to ALIGNED_API_KEY env var)
            base_url: Base URL for API (defaults to https://api.alignedmachines.si)
            timeout: Request timeout in seconds
        """
        self._api_key = api_key or os.getenv("ALIGNED_API_KEY")
        if not self._api_key:
            raise AlignedValidationError(
                "API key required. Pass api_key= or set ALIGNED_API_KEY env var."
            )

        self._base_url = base_url or os.getenv(
            "ALIGNED_BASE_URL",
            "https://api.alignedmachines.si"
        )
        self._timeout = timeout

        self._http_client = httpx.Client()
        self._auth_headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        # Namespaced interfaces
        self.chat = type('Chat', (), {'completions': Completions(self)})()
        self.redteam = RedTeamRunner(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        """Close HTTP client."""
        self._http_client.close()
