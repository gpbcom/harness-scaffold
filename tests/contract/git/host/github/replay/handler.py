from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler
from typing import Dict, Optional
from urllib.parse import parse_qs, urlsplit

# Third-party imports
from pydantic import JsonValue


class GitHubReplayHandler(BaseHTTPRequestHandler):
    def _answer(self, method: str) -> None:
        replay = getattr(self.server, "replay")  # noqa: B009
        parts = urlsplit(self.path)
        query: Dict[str, str] = {key: values[0] for key, values in parse_qs(parts.query).items()}
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b""
        body: Optional[JsonValue] = json.loads(raw) if raw else None
        status, headers, payload = replay.answer(method, parts.path, query, body, self.headers.get("Authorization"))
        data = b"" if payload is None else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        if data:
            self.send_header("Content-Type", "application/json")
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
