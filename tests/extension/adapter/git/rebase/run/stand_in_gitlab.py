from __future__ import annotations

# Standard library imports
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple, Union
from urllib.parse import parse_qs

# Third-party imports
from pydantic import JsonValue

MergeRequestT = Dict[str, Union[int, bool]]


class StandInGitLabServer:
    """A local HTTP server answering the merge request endpoints of GitLab's API, recording every request."""

    LIST_PATH: ClassVar[str] = "/api/v4/projects/7/merge_requests"
    ONE_PATH: ClassVar[Pattern[str]] = re.compile(r"^/api/v4/projects/7/merge_requests/(\d+)(/rebase|/notes)?$")

    def __init__(self, merge_requests: List[MergeRequestT]) -> None:
        self.merge_requests = merge_requests
        self.requests: List[Tuple[str, str, Optional[str], JsonValue]] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def url(self) -> str:
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def answer(self, method: str, target: str) -> Tuple[int, JsonValue]:
        path, _, query = target.partition("?")
        if method == "GET" and path == self.LIST_PATH:
            values = parse_qs(query)
            size = int(values.get("per_page", ["20"])[0])
            first = (int(values.get("page", ["1"])[0]) - 1) * size
            return 200, [{"iid": item["iid"]} for item in self.merge_requests[first : first + size]]
        found = self.ONE_PATH.match(path)
        if found:
            for item in self.merge_requests:
                if item["iid"] != int(found.group(1)):
                    continue
                if method == "GET" and found.group(2) is None:
                    state: Dict[str, JsonValue] = {
                        "iid": item["iid"],
                        "has_conflicts": item.get("has_conflicts", False),
                    }
                    if parse_qs(query).get("include_diverged_commits_count") == ["true"]:
                        state["diverged_commits_count"] = item.get("diverged_commits_count", 0)
                    return 200, state
                if method == "PUT" and found.group(2) == "/rebase":
                    if item.get("rebase_fails", False):
                        return 403, {"message": "403 Forbidden"}
                    return 202, {"rebase_in_progress": True}
                if method == "POST" and found.group(2) == "/notes":
                    return 201, {"id": 1}
        return 404, {"message": "404 Not Found"}

    def listen(self) -> None:
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self._answer("GET")

            def do_POST(self) -> None:
                self._answer("POST")

            def do_PUT(self) -> None:
                self._answer("PUT")

            def log_message(self, format: str, *args: str) -> None:
                return

            def _answer(self, method: str) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                sent = json.loads(self.rfile.read(length)) if length else None
                stand_in.requests.append((method, self.path, self.headers.get("PRIVATE-TOKEN"), sent))
                status, answered = stand_in.answer(method, self.path)
                body = json.dumps(answered).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
