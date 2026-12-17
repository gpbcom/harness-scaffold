from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler
from typing import Dict, List, Optional, Tuple, cast
from urllib.parse import parse_qs, unquote

# Third-party imports
from pydantic import JsonValue


class GitLabStandInHandler(BaseHTTPRequestHandler):
    PREFIX = "/api/v4"
    PER_PAGE_DEFAULT = 20

    def do_GET(self) -> None:
        self._serve("GET")

    def do_POST(self) -> None:
        self._serve("POST")

    def do_PUT(self) -> None:
        self._serve("PUT")

    def do_DELETE(self) -> None:
        self._serve("DELETE")

    def _page(self, answer: JsonValue, query: Dict[str, str]) -> Tuple[JsonValue, Optional[str]]:
        if not isinstance(answer, list):
            return answer, None
        per_page = int(query.get("per_page", self.PER_PAGE_DEFAULT))
        page = int(query.get("page", "1"))
        start = (page - 1) * per_page
        window: JsonValue = answer[start : start + per_page]
        return window, str(page + 1) if start + per_page < len(answer) else ""

    def _serve(self, method: str) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b""
        body = cast(Optional[Dict[str, JsonValue]], json.loads(raw.decode("utf-8")) if raw else None)
        raw_path, _, raw_query = self.path.partition("?")
        if raw_path.startswith(self.PREFIX):
            raw_path = raw_path[len(self.PREFIX) :]
        parts: List[str] = [unquote(part) for part in raw_path.split("/") if part]
        query = {key: values[0] for key, values in parse_qs(raw_query, keep_blank_values=True).items()}
        token = self.headers.get("PRIVATE-TOKEN", "")
        stand_in.record(method, "/" + "/".join(parts), query, body, token)
        status: int
        answer: JsonValue
        failure = stand_in.take_failure() if token == stand_in.TOKEN else None
        if token != stand_in.TOKEN:
            status, answer = 401, {"message": "401 Unauthorized"}
        elif failure is not None:
            status, answer = failure, {"message": "Stand-in failure."}
        else:
            status, answer = stand_in.workspace.answer(method, parts, query, body)
        next_page: Optional[str] = None
        if status == 200:
            answer, next_page = self._page(answer, query)
        payload = json.dumps(answer).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        if next_page is not None:
            self.send_header("X-Next-Page", next_page)
        if status == 429:
            self.send_header("Retry-After", "0")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: str) -> None:
        return None
