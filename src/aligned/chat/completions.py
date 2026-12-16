"""Chat completions API."""
import httpx
import os
from typing import TYPE_CHECKING

from ..models import ChatCompletion, Message
from ..exceptions import (
    AlignedAPIError,
    AlignedAuthError,
    AlignedRateLimitError,
    AlignedTimeoutError,
    AlignedConnectionError,
)

if TYPE_CHECKING:
    from ..client import AlignedClient
    from ..async_client import AsyncAlignedClient


class Completions:
    """Synchronous chat completions interface."""

    def __init__(self, client: "AlignedClient"):
        self._client = client

    def create(
        self,
        *,
        model: str,
        messages: list[dict[str, str]] | list[Message],
        temperature: float = 1.0,
        max_tokens: int | None = None,
        stream: bool = False,
    ) -> ChatCompletion:
        """Create a chat completion.

        Args:
            model: Model identifier (e.g., "aligned-1")
            messages: List of message dicts or Message objects
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response

        Returns:
            ChatCompletion response

        Raises:
            AlignedAuthError: Invalid or missing API key
            AlignedRateLimitError: Rate limit exceeded
            AlignedAPIError: Other API errors
        """
        if stream:
            raise NotImplementedError("Streaming not yet implemented")

        # Normalize messages to dicts
        messages_data = [
            msg if isinstance(msg, dict) else msg.model_dump()
            for msg in messages
        ]

        payload = {
            "model": model,
            "messages": messages_data,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        try:
            response = self._client._http_client.post(
                f"{self._client._base_url}/v1/chat/completions",
                json=payload,
                headers=self._client._auth_headers,
                timeout=self._client._timeout,
            )
            response.raise_for_status()
            return ChatCompletion(**response.json())

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise AlignedAuthError("Invalid or missing API key", status_code=401)
            elif e.response.status_code == 429:
                raise AlignedRateLimitError("Rate limit exceeded", status_code=429)
            else:
                raise AlignedAPIError(
                    f"API request failed: {e.response.text}",
                    status_code=e.response.status_code,
                    response_body=e.response.text,
                )
        except httpx.TimeoutException:
            raise AlignedTimeoutError("Request timed out")
        except httpx.ConnectError as e:
            raise AlignedConnectionError(f"Connection failed: {e}")


class AsyncCompletions:
    """Asynchronous chat completions interface."""

    def __init__(self, client: "AsyncAlignedClient"):
        self._client = client

    async def create(
        self,
        *,
        model: str,
        messages: list[dict[str, str]] | list[Message],
        temperature: float = 1.0,
        max_tokens: int | None = None,
        stream: bool = False,
    ) -> ChatCompletion:
        """Create a chat completion asynchronously."""
        if stream:
            raise NotImplementedError("Streaming not yet implemented")

        messages_data = [
            msg if isinstance(msg, dict) else msg.model_dump()
            for msg in messages
        ]

        payload = {
            "model": model,
            "messages": messages_data,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        try:
            response = await self._client._http_client.post(
                f"{self._client._base_url}/v1/chat/completions",
                json=payload,
                headers=self._client._auth_headers,
                timeout=self._client._timeout,
            )
            response.raise_for_status()
            return ChatCompletion(**response.json())

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise AlignedAuthError("Invalid or missing API key", status_code=401)
            elif e.response.status_code == 429:
                raise AlignedRateLimitError("Rate limit exceeded", status_code=429)
            else:
                raise AlignedAPIError(
                    f"API request failed: {e.response.text}",
                    status_code=e.response.status_code,
                    response_body=e.response.text,
                )
        except httpx.TimeoutException:
            raise AlignedTimeoutError("Request timed out")
        except httpx.ConnectError as e:
            raise AlignedConnectionError(f"Connection failed: {e}")
