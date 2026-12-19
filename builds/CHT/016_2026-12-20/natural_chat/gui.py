"""A small local web server for the WhatsApp-style browser chat."""

import json
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from natural_chat.chat import Chat
from natural_chat.config import Config
from natural_chat.openrouter import OpenRouterClient, OpenRouterError

PAGE = Path(__file__).with_name("page.html")
HOST = "127.0.0.1"
PORT = 8765
WAIT_SECONDS = 25.0  # how long a GET /events waits for something new before answering empty


class Events:
    """Everything the Chat reports, in order. The page long-polls for the ones it hasn't seen."""

    def __init__(self) -> None:
        self.items: list[dict[str, str]] = []
        self.changed = threading.Condition()
        self.chat: Chat | None = None

    def __call__(self, kind: str, text: str) -> None:
        name = self.chat.name if self.chat else ""
        with self.changed:
            self.items.append({"kind": kind, "text": text, "name": name})
            self.changed.notify_all()

    def since(self, n: int, wait: float = 0.0) -> list[dict[str, str]]:
        """Events after the first n. If there are none yet, wait up to `wait` seconds for one."""
        n = max(n, 0)
        with self.changed:
            self.changed.wait_for(lambda: len(self.items) > n, timeout=wait)
            return self.items[n:]


def worker(chat: Chat, inbox: "queue.Queue[str]", new: str | None, persona: Path | None) -> None:
    """Runs the Chat, handling the user's messages one at a time, in order."""
    try:
        chat.start(new, persona)
    except (OpenRouterError, RuntimeError, OSError) as error:
        chat.show("note", f"(error: {error})")
    while True:
        text = inbox.get()
        try:
            if not chat.handle(text):
                chat.show("note", "(saved. to quit, close the tab and press Ctrl+C)")
        except (OpenRouterError, RuntimeError, OSError) as error:
            chat.show("note", f"(error: {error})")


def make_handler(events: Events, inbox: "queue.Queue[str]") -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            url = urlparse(self.path)
            if url.path == "/":
                self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif url.path == "/events":
                since = parse_qs(url.query).get("since", ["0"])[0]
                n = int(since) if since.isdigit() else 0
                new = events.since(n, WAIT_SECONDS)
                body = json.dumps({"events": new, "next": n + len(new)})
                self.reply(200, body.encode(), "application/json")
            else:
                self.reply(404, b"not found", "text/plain")

        def do_POST(self) -> None:
            if self.path != "/send":
                self.reply(404, b"not found", "text/plain")
                return
            length = int(self.headers.get("Content-Length", 0))
            try:
                text = str(json.loads(self.rfile.read(length))["text"])
            except (ValueError, KeyError, TypeError):
                self.reply(400, b"bad request", "text/plain")
                return
            inbox.put(text)
            self.reply(200, b"{}", "application/json")

        def reply(self, status: int, body: bytes, content_type: str) -> None:
            try:
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass  # the page was reloaded or closed while waiting; nothing to do

        def log_message(self, format: str, *args: object) -> None:
            pass  # keep the terminal quiet

    return Handler


def run(
    config: Config,
    client: OpenRouterClient,
    new: str | None,
    persona: Path | None,
    language: str = "English",
) -> None:
    events = Events()
    chat = Chat(config, client, events, language=language)
    events.chat = chat
    inbox: queue.Queue[str] = queue.Queue()
    threading.Thread(target=worker, args=(chat, inbox, new, persona), daemon=True).start()
    server = ThreadingHTTPServer((HOST, PORT), make_handler(events, inbox))
    url = f"http://{HOST}:{PORT}/"
    print(f"Model: {config.model}")
    print(f"Chat is running. Open {url} in your browser. Press Ctrl+C to quit.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
        chat.save()
