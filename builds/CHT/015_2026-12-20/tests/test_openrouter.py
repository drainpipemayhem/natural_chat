import http.client
import io
import unittest

from natural_chat.openrouter import OpenRouterClient, OpenRouterError

SSE = b'data: {"choices":[{"delta":{"content":"hey "}}]}\n\ndata: {"choices":[{"delta":{"content":"there"}}]}\n\ndata: [DONE]\n\n'


class FakeResponse(io.BytesIO):
    def __init__(self, body: bytes, status: int = 200) -> None:
        super().__init__(body)
        self.status = status


class FakeConnection:
    def __init__(self, fail_first: bool = False, status: int = 200) -> None:
        self.fail_first = fail_first
        self.status = status
        self.requests = 0
        self.closed = False

    def request(self, method: str, path: str, body: bytes, headers: dict[str, str]) -> None:
        self.requests += 1
        if self.fail_first:
            self.fail_first = False
            raise http.client.RemoteDisconnected("dropped")

    def getresponse(self) -> FakeResponse:
        return FakeResponse(SSE if self.status == 200 else b"nope", self.status)

    def close(self) -> None:
        self.closed = True


def client_with(connections: list[FakeConnection]) -> tuple[OpenRouterClient, list[FakeConnection]]:
    made: list[FakeConnection] = []

    def connect() -> FakeConnection:
        made.append(connections.pop(0))
        return made[-1]

    return OpenRouterClient("key", "model", connect=connect), made


class ConnectionTests(unittest.TestCase):
    def test_one_connection_is_reused(self) -> None:
        client, made = client_with([FakeConnection()])
        self.assertEqual(client.complete([]), "hey there")
        self.assertEqual(client.complete([]), "hey there")
        self.assertEqual(len(made), 1)
        self.assertEqual(made[0].requests, 2)

    def test_dropped_connection_reconnects_once(self) -> None:
        client, made = client_with([FakeConnection(fail_first=True), FakeConnection()])
        self.assertEqual(client.complete([]), "hey there")
        self.assertEqual(len(made), 2)
        self.assertTrue(made[0].closed)

    def test_gives_up_after_second_drop(self) -> None:
        client, _ = client_with([FakeConnection(fail_first=True), FakeConnection(fail_first=True)])
        with self.assertRaisesRegex(OpenRouterError, "connection problem"):
            client.complete([])

    def test_error_status_raises(self) -> None:
        client, _ = client_with([FakeConnection(status=401)])
        with self.assertRaisesRegex(OpenRouterError, "401"):
            client.complete([])
