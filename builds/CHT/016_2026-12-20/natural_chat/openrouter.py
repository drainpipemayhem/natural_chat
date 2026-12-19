"""The only place that talks to OpenRouter. Keeps one connection open and reuses it."""

import http.client
import json
import threading
from collections.abc import Callable, Iterator

HOST = "openrouter.ai"
PATH = "/api/v1/chat/completions"

Message = dict[str, str]
Connect = Callable[[], http.client.HTTPConnection]

# Errors that mean the kept-open connection was dropped and a fresh one may work.
DROPPED = (http.client.RemoteDisconnected, BrokenPipeError, ConnectionResetError, ConnectionAbortedError)


class OpenRouterError(Exception):
    """Raised when OpenRouter returns an error."""


class OpenRouterClient:
    def __init__(
        self, api_key: str, model: str, timeout: float = 120.0, connect: Connect | None = None
    ) -> None:
        self.model = model
        self.connect = connect or (lambda: http.client.HTTPSConnection(HOST, timeout=timeout))
        self.connection: http.client.HTTPConnection | None = None
        self.lock = threading.Lock()  # one call at a time on the one connection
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
        with self.lock:
            done = False
            try:
                response = self._post(json.dumps(payload).encode())
                for raw in response:
                    piece = parse_sse_line(raw.decode("utf-8").rstrip("\r\n"))
                    if piece is None:
                        break
                    yield piece
                response.read()  # finish the response so the connection can be reused
                done = True
            except http.client.HTTPException as error:
                raise OpenRouterError(f"connection problem: {error!r}") from None
            finally:
                if not done:
                    self.close()  # unknown state: start fresh next time

    def complete(self, messages: list[Message], temperature: float = 0.9) -> str:
        """Return the whole reply. It streams, but nothing is shown until the end."""
        return "".join(self.stream(messages, temperature)).strip()

    def close(self) -> None:
        if self.connection:
            self.connection.close()
            self.connection = None

    def _post(self, body: bytes) -> http.client.HTTPResponse:
        """Send on the kept-open connection. If it was dropped, reconnect and retry once."""
        for attempt in (1, 2):
            if self.connection is None:
                self.connection = self.connect()
            try:
                self.connection.request("POST", PATH, body=body, headers=self.headers)
                response = self.connection.getresponse()
                break
            except DROPPED:
                self.close()
                if attempt == 2:
                    raise
        if response.status != 200:
            text = response.read().decode("utf-8", "replace")
            raise OpenRouterError(f"OpenRouter {response.status}: {text}")
        return response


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
