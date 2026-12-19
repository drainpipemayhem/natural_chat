"""The only place that talks to OpenRouter."""

import json
import urllib.error
import urllib.request
from collections.abc import Iterator

API_URL = "https://openrouter.ai/api/v1/chat/completions"

Message = dict[str, str]


class OpenRouterError(Exception):
    """Raised when OpenRouter returns an error."""


class OpenRouterClient:
    def __init__(self, api_key: str, model: str, timeout: float = 120.0) -> None:
        self.model = model
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "X-Title": "natural-chat",
        }

    def stream(self, messages: list[Message], temperature: float = 0.9) -> Iterator[str]:
        """Yield the reply's text pieces as they arrive."""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
        }
        request = urllib.request.Request(
            API_URL, data=json.dumps(payload).encode(), headers=self.headers, method="POST"
        )
        try:
            response = urllib.request.urlopen(request, timeout=self.timeout)
        except urllib.error.HTTPError as error:
            body = error.read().decode("utf-8", "replace")
            raise OpenRouterError(f"OpenRouter {error.code}: {body}") from None
        with response:
            for raw in response:
                piece = parse_sse_line(raw.decode("utf-8").rstrip("\r\n"))
                if piece is None:
                    break
                yield piece

    def complete(self, messages: list[Message], temperature: float = 0.9) -> str:
        """Return the whole reply. It streams, but nothing is shown until the end."""
        return "".join(self.stream(messages, temperature)).strip()


def parse_sse_line(line: str) -> str | None:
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
