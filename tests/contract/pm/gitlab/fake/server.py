from __future__ import annotations

# Standard library imports
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, cast

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.gitlab.fake.handler import GitLabStandInHandler
from tests.contract.pm.gitlab.fake.workspace import GitLabWorkspace


class GitLabStandIn:
    TOKEN: ClassVar[str] = "glpat-standin-0123456789"
    PROJECT: ClassVar[str] = "acme/tools/demo"

    def __init__(self, recording: Path) -> None:
        self.workspace = GitLabWorkspace(recording)
        self.requests: List[Dict[str, JsonValue]] = []
        self.tokens: List[str] = []
        self._failures: List[int] = []
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def record(
        self, method: str, path: str, query: Dict[str, str], body: Optional[Dict[str, JsonValue]], token: str
    ) -> None:
        with self._lock:
            self.requests.append({"method": method, "path": path, "query": dict(query), "body": body})
            self.tokens.append(token)

    def take_failure(self) -> Optional[int]:
        with self._lock:
            return self._failures.pop(0) if self._failures else None

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), GitLabStandInHandler)
        self._server.daemon_threads = True
        setattr(self._server, "stand_in", self)  # noqa: B010
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def close(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=10)
            self._thread = None

    def fail_next(self, status: int, count: int = 1) -> None:
        with self._lock:
            self._failures.extend([status] * count)

    def count(self, method: str, path: str) -> int:
        with self._lock:
            return sum(1 for request in self.requests if (request["method"], request["path"]) == (method, path))

    def bodies(self, method: str, path: str) -> List[Dict[str, JsonValue]]:
        with self._lock:
            return [
                cast(Dict[str, JsonValue], request["body"] or {})
                for request in self.requests
                if (request["method"], request["path"]) == (method, path)
            ]

    def without_boards(self) -> None:
        self.workspace.without_boards()

    def without_epics(self) -> None:
        self.workspace.without_epics()

    def without_blocking(self) -> None:
        self.workspace.without_blocking()

    def without_scopes(self) -> None:
        self.workspace.without_scopes()

    def in_user_namespace(self) -> None:
        self.workspace.in_user_namespace()
