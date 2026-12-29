from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import List


class StandInServer:
    """A local HTTP server on 127.0.0.1 that serves one wheel file and records the path of each request."""

    def __init__(self, name: str, content: bytes) -> None:
        self.name = name
        self.content = content
        self.paths: List[str] = []
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                stand_in.paths.append(self.path)
                found = self.path == f"/{stand_in.name}"
                body = stand_in.content if found else b""
                self.send_response(200 if found else 404)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def url(self) -> str:
        """Return the URL of the wheel file."""
        return f"http://127.0.0.1:{self.server.server_address[1]}/{self.name}"

    def close(self) -> None:
        """Stop the server and free its port."""
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
