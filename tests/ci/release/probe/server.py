from __future__ import annotations

# Standard library imports
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread
from types import TracebackType
from typing import ClassVar, Dict, Optional, Type


class StandInServer:
    """A local HTTP server with one path per kind of answer, which counts the requests made to each path."""

    STATUSES: ClassVar[Dict[str, int]] = {"/ok": 200, "/moved": 302, "/missing": 404, "/broken": 500, "/flaky": 200}
    FLAKY_FAILURES: ClassVar[int] = 2

    def __init__(self) -> None:
        self.requests: Counter[str] = Counter()
        self.lock = Lock()
        self.server: Optional[ThreadingHTTPServer] = None

    def __enter__(self) -> StandInServer:
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                status = stand_in.status(self.path)
                self.send_response(status)
                if status == 302:
                    self.send_header("Location", "/ok")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(
        self,
        kind: Optional[Type[BaseException]],
        error: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def url(self, path: str) -> str:
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}{path}"

    def status(self, path: str) -> int:
        """Count one request to ``path`` and return the status it is answered with."""
        with self.lock:
            self.requests[path] += 1
            if path == "/flaky" and self.requests[path] <= self.FLAKY_FAILURES:
                return 503
        return self.STATUSES.get(path, 404)
