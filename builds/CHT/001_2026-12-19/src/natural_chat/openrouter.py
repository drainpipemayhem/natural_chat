"""The only place that talks to OpenRouter."""

import json
from collections.abc import Iterator

import httpx

API_URL = "https://openrouter.ai/api/v1/chat/completions"

Message = dict[str, str]


class OpenRouterError(Exception):
    """Raised when OpenRouter returns an error."""


class OpenRouterClient:
    def __init__(self, api_key: str, model: str, timeout: float = 120.0) -> None:
        self.model = model
        self._http = httpx.Client(
            timeout=timeout,
            headers={"Authorization": f"Bearer {api_key}", "X-Title": "natural-chat"},
        )

    def stream(self, messages: list[Message], temperature: float = 0.9) -> Iterator[str]:
        """Yield the reply's text pieces as they arrive."""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
        }
        with self._http.stream("POST", API_URL, json=payload) as response:
            if response.status_code != 200:
                response.read()
                raise OpenRouterError(f"OpenRouter {response.status_code}: {response.text}")
            for line in response.iter_lines():
                piece = _parse_sse_line(line)
                if piece is None:
                    break
                yield piece

    def complete(self, messages: list[Message], temperature: float = 0.9) -> str:
        """Return the whole reply. It streams, but nothing is shown until the end."""
        return "".join(self.stream(messages, temperature)).strip()

    def close(self) -> None:
        self._http.close()


def _parse_sse_line(line: str) -> str | None:
    """Return the text in one SSE line, "" if there is none, or None when the stream ends."""
    if not line.startswith("data:"):
        return ""
    data = line.removeprefix("data:").strip()
    if data == "[DONE]":
        return None
    event = json.loads(data)
    if "error" in event:
        raise OpenRouterError(str(event["error"]))
    choices = event.get("choices") or [{}]
    return choices[0].get("delta", {}).get("content") or ""
