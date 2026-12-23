from __future__ import annotations

# Standard library imports
import json
import threading
from http.server import ThreadingHTTPServer
from typing import Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.github.recording.board import RepositoryBoard
from tests.contract.pm.github.recording.handler import ApiRequestHandler


class RecordedGitHubApi:
    """A local stand-in for GitHub's GraphQL and REST APIs, in the standard library only."""

    GRAPHQL_PATH = "/api/graphql"
    REST_PREFIX = "/api/v3"

    def __init__(
        self,
        owner: str = "octo-org",
        repository: str = "roadmap",
        columns: Sequence[str] = ("Backlog", "Ready", "Planned", "Running", "In review", "Done"),
        scopes: Optional[str] = "project, repo",
        sub_issues: bool = True,
    ) -> None:
        self.owner = owner
        self.repository = repository
        self.scopes = scopes
        self.operations: List[str] = []
        self.variables: List[Dict[str, JsonValue]] = []
        self.authorizations: List[str] = []
        self.board = RepositoryBoard(owner, repository, columns, sub_issues)
        self._failures: List[Tuple[int, str, Dict[str, str]]] = []
        self._refusals: Dict[str, Tuple[str, str]] = {}
        self._spared = 0
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    @property
    def graphql_url(self) -> str:
        return self.url + self.GRAPHQL_PATH

    @property
    def rest_url(self) -> str:
        return self.url + self.REST_PREFIX

    @property
    def site(self) -> str:
        return f"{self.url}/{self.owner}/{self.repository}"

    def _parsed(self, body: str) -> Dict[str, JsonValue]:
        try:
            loaded = json.loads(body) if body else {}
        except ValueError:
            return {}
        return loaded if isinstance(loaded, dict) else {}

    def _reply(self, status: int, payload: JsonValue) -> Tuple[int, Dict[str, str], bytes]:
        headers = {"Content-Type": "application/json"}
        if self.scopes is not None:
            headers["X-OAuth-Scopes"] = self.scopes
        return status, headers, json.dumps(payload).encode("utf-8")

    def _failing(self) -> bool:
        if self._failures and self._spared:
            self._spared -= 1
            return False
        return bool(self._failures)

    def _graphql(self, request: Dict[str, JsonValue]) -> Tuple[int, Dict[str, str], bytes]:
        name = str(request.get("operationName") or "")
        raw = request.get("variables")
        variables = raw if isinstance(raw, dict) else {}
        if self._failing():
            return self._failure()
        self.operations.append(name)
        self.variables.append(variables)
        if name in self._refusals:
            kind, message = self._refusals[name]
            return self._reply(200, {"data": None, "errors": [{"type": kind, "message": message}]})
        return self._reply(*self.board.graphql(name, variables))

    def _rest(self, method: str, path: str, raw_query: str, body: str) -> Tuple[int, Dict[str, str], bytes]:
        payload = self._parsed(body)
        if self._failing():
            return self._failure()
        relative = path[len(self.REST_PREFIX) :] if path.startswith(self.REST_PREFIX) else ""
        self.operations.append(f"{method} {relative}")
        self.variables.append(payload)
        return self._reply(*self.board.rest(method, relative, raw_query, payload))

    def _failure(self) -> Tuple[int, Dict[str, str], bytes]:
        status, text, extra = self._failures.pop(0)
        headers = {"Content-Type": "application/json", **extra}
        if self.scopes is not None:
            headers.setdefault("X-OAuth-Scopes", self.scopes)
        return status, headers, text.encode("utf-8")

    def answer(
        self, method: str, path: str, raw_query: str, body: str, authorization: str
    ) -> Tuple[int, Dict[str, str], bytes]:
        with self._lock:
            self.authorizations.append(authorization)
            if method == "POST" and path == self.GRAPHQL_PATH:
                return self._graphql(self._parsed(body))
            return self._rest(method, path, raw_query, body)

    def start(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), ApiRequestHandler)
        self._server.daemon_threads = True
        setattr(self._server, "recorded", self)  # noqa: B010
        self.board.base_url = self.url
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=10)
            self._thread = None

    def fail_next(self, status: int, body: str = "", headers: Optional[Dict[str, str]] = None, after: int = 0) -> None:
        self._spared = after
        self._failures.append((status, body, dict(headers or {})))

    def refuse(self, name: str, error_type: str, message: str) -> None:
        self._refusals[name] = (error_type, message)

    def seed_issue(self, title: str, body: str = "", labels: Sequence[str] = ()) -> str:
        return self.board.seed_issue(title, body, labels)

    def seed_labels(self, names: Sequence[str]) -> None:
        self.board.seed_labels(names)

    def seed_projects(self, titles: Sequence[str]) -> None:
        self.board.seed_projects(titles)

    def seed_milestones(self, titles: Sequence[str]) -> None:
        self.board.seed_milestones(titles)

    def seed_assignee(self, issue_id: str, user_id: str) -> None:
        self.board.seed_assignee(issue_id, user_id)

    def seed_comment(self, issue_id: str, body: Optional[str]) -> None:
        self.board.seed_comment(issue_id, body)

    def comments(self, issue_id: str) -> List[Optional[str]]:
        return self.board.comments(issue_id)

    def issues(self) -> List[Dict[str, JsonValue]]:
        return self.board.issues()

    def projects(self) -> List[Dict[str, JsonValue]]:
        return self.board.projects()

    def labels(self) -> List[str]:
        return self.board.labels()

    def milestones(self) -> List[Dict[str, JsonValue]]:
        return self.board.milestones()
