from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler
from typing import Dict, Optional, cast

# Third-party imports
from pydantic import JsonValue


class ShortcutStandInHandler(BaseHTTPRequestHandler):
    PREFIX = "/api/v3"

    def do_GET(self) -> None:
        self._serve("GET")

    def do_POST(self) -> None:
        self._serve("POST")

    def do_PUT(self) -> None:
        self._serve("PUT")

    def _serve(self, method: str) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b""
        body = cast(Optional[Dict[str, JsonValue]], json.loads(raw.decode("utf-8")) if raw else None)
        path = self.path.split("?", 1)[0]
        if path.startswith(self.PREFIX):
            path = path[len(self.PREFIX) :]
        token = self.headers.get("Shortcut-Token", "")
        stand_in.record(method, path, body, token)
        status: int
        answer: JsonValue
        failure = stand_in.take_failure() if token == stand_in.TOKEN else None
        if token != stand_in.TOKEN:
            status, answer = 401, {"message": "Missing or invalid Shortcut-Token."}
        elif failure is not None:
            status, answer = failure, {"message": "Stand-in failure."}
        else:
            status, answer = stand_in.workspace.answer(method, path, body)
        payload = json.dumps(answer).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: str) -> None:
        return None
