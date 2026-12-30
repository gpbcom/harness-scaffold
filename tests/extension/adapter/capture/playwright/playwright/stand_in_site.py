from __future__ import annotations

# Standard library imports
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Dict, List, Optional, Tuple


class StandInSite:
    """A local HTTP server that serves the given pages, each with its status, and records the paths asked."""

    def __init__(self, pages: Optional[Dict[str, Tuple[int, str]]] = None) -> None:
        self.pages: Dict[str, Tuple[int, str]] = dict(pages or {})
        self.paths: List[str] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def port(self) -> int:
        assert self.server is not None
        return self.server.server_address[1]

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def listen(self) -> None:
        site = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                path = self.path.split("?")[0]
                site.paths.append(path)
                status, html = site.pages.get(path, (404, "<p>Not found</p>"))
                body = html.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "text/html; charset=utf-8")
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
