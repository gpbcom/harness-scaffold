from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from types import TracebackType
from typing import Dict, List, Optional, Type


class StandInIndex:
    """A local HTTP server that answers ``GET /pypi/<name>/<version>/json`` with the status set for each path."""

    def __init__(self, statuses: Optional[Dict[str, int]] = None) -> None:
        self.statuses: Dict[str, int] = dict(statuses) if statuses else {}
        self.paths: List[str] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def url(self) -> str:
        """Return the base URL of the running server."""
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def __enter__(self) -> StandInIndex:
        self.start()
        return self

    def __exit__(
        self,
        error_type: Optional[Type[BaseException]],
        error: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        self.close()

    def start(self) -> None:
        """Serve on a free port of 127.0.0.1 from a thread."""
        index = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                index.paths.append(self.path)
                status = index.statuses.get(self.path, 404)
                body = b'{"info": {"name": "harness-scaffold"}}' if status == 200 else b"{}"
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        """Stop the server and free its port."""
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
