from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import ClassVar, Dict, List, Optional


class StandInSite:
    """A local HTTP server that serves HTML pages and one JSON path, and records the headers of every request."""

    DATA_PATH: ClassVar[str] = "/data"

    def __init__(self) -> None:
        self.pages: Dict[str, str] = {}
        self.headers: List[Dict[str, str]] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def url(self) -> str:
        assert self.server is not None
        return f"http://127.0.0.1:{self.port}"

    @property
    def port(self) -> int:
        assert self.server is not None
        return self.server.server_address[1]

    def listen(self) -> None:
        site = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                site.headers.append({key.lower(): value for key, value in self.headers.items()})
                path = self.path.split("?")[0]
                found = path in site.pages or path == site.DATA_PATH
                content_type = "application/json" if path == site.DATA_PATH else "text/html; charset=utf-8"
                body = site.pages.get(path, '<a href="/linked-from-an-error">no</a>').encode("utf-8")
                self.send_response(200 if found else 404)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
