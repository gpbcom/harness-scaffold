from __future__ import annotations

# Standard library imports
from http.server import BaseHTTPRequestHandler


class RecordedHandler(BaseHTTPRequestHandler):
    def _answer(self, method: str) -> None:
        recorded = getattr(self.server, "recorded")  # noqa: B009
        path, _, raw_query = self.path.partition("?")
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length else ""
        status, headers, data = recorded.answer(method, path, raw_query, body, self.headers.get("PRIVATE-TOKEN", ""))
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        self._answer("GET")

    def do_POST(self) -> None:
        self._answer("POST")

    def do_PUT(self) -> None:
        self._answer("PUT")

    def do_PATCH(self) -> None:
        self._answer("PATCH")

    def do_DELETE(self) -> None:
        self._answer("DELETE")

    def log_message(self, format: str, *args: str) -> None:
        return None
