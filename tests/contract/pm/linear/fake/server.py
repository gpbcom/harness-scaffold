from __future__ import annotations

# Standard library imports
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.linear.fake.graphql_selection import GraphqlSelection
from tests.contract.pm.linear.fake.handler import LinearStandInHandler
from tests.contract.pm.linear.fake.workspace import LinearWorkspace


class LinearStandIn:
    """A local HTTP stand-in that answers Linear's GraphQL shapes from a recording."""

    TOKEN: ClassVar[str] = "lin_api_standin0123456789abcdef"

    def __init__(self, recording: Path) -> None:
        self.workspace = LinearWorkspace(recording)
        self.selection = GraphqlSelection()
        self.requests: List[Dict[str, JsonValue]] = []
        self.authorizations: List[str] = []
        self._failures: List[Tuple[int, Optional[str]]] = []
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}/graphql"

    def fail_next(self, status: int, code: Optional[str], count: int = 1) -> None:
        with self._lock:
            self._failures.extend([(status, code)] * count)

    def forbid(self, from_state: str, to_state: str) -> None:
        self.workspace.forbid(from_state, to_state)

    def refuse_projects(self) -> None:
        self.workspace.refuse_projects()

    def respond(self, authorization: str, body: Dict[str, JsonValue]) -> Tuple[int, Dict[str, JsonValue]]:
        with self._lock:
            self.requests.append(body)
            self.authorizations.append(authorization)
            if self._failures:
                status, code = self._failures.pop(0)
                error: Dict[str, JsonValue] = {"message": "Stand-in failure."}
                if code is not None:
                    error["extensions"] = {"code": code}
                return status, {"errors": [error]}
            if authorization != self.TOKEN:
                return 401, {
                    "errors": [
                        {
                            "message": "Authentication required, not authenticated.",
                            "extensions": {"code": "AUTHENTICATION_ERROR"},
                        }
                    ]
                }
            name = body.get("operationName")
            variables = body.get("variables")
            query = body.get("query")
            tree = self.selection.parse(query if isinstance(query, str) else "")
            status, answer = self.workspace.answer(
                name if isinstance(name, str) else "", variables if isinstance(variables, dict) else {}, tree
            )
            if isinstance(answer.get("data"), dict):
                answer = {**answer, "data": self.selection.apply(answer["data"], tree)}
            return status, answer

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), LinearStandInHandler)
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
