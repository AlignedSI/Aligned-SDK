"""Asynchronous AsyncAlignedClient."""
import os
import httpx

from .chat.completions import AsyncCompletions
from .redteam.async_runner import AsyncRedTeamRunner
from .exceptions import AlignedValidationError


class AsyncAlignedClient:
    """Asynchronous client for Aligned API.

    Example:
        >>> async with AsyncAlignedClient() as client:
        ...     response = await client.chat.completions.create(
        ...         model="aligned-1",
        ...         messages=[{"role": "user", "content": "Hello"}]
        ...     )
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 60.0,
    ):
        """Initialize async Aligned client.

        Args:
            api_key: API key (defaults to ALIGNED_API_KEY env var)
            base_url: Base URL for API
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

        self._http_client = httpx.AsyncClient()
        self._auth_headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        # Namespaced interfaces
        self.chat = type('Chat', (), {'completions': AsyncCompletions(self)})()
        self.redteam = AsyncRedTeamRunner(self)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def close(self):
        """Close HTTP client."""
        await self._http_client.aclose()
