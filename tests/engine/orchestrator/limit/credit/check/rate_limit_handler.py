from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler


class RateLimitHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length) or b"{}")
        requests_per_minute = int(body.get("requests-per-minute", 0))
        provider = getattr(self.server, "provider")  # noqa: B009
        status = 200
        if self.path == "/begin":
            status = 200 if provider.begin(requests_per_minute) else 429
        elif self.path == "/end":
            provider.end(requests_per_minute)
        else:
            status = 404
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, format: str, *args: str) -> None:
        return None
