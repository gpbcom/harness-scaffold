from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler
from typing import Dict

# Third-party imports
from pydantic import JsonValue


class LinearStandInHandler(BaseHTTPRequestHandler):
    """Answers one POST of the recorded Linear API from the stand-in of its server."""

    def log_message(self, format: str, *args: str) -> None:  # noqa: A002
        return None

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        authorization = self.headers.get("Authorization", "")
        try:
            loaded = json.loads(raw)
        except ValueError:
            loaded = None
        body: Dict[str, JsonValue] = loaded if isinstance(loaded, dict) else {}
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        status, answer = stand_in.respond(authorization, body)
        payload = json.dumps(answer).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
