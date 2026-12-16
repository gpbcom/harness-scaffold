from __future__ import annotations

# Standard library imports
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.shortcut.fake.handler import ShortcutStandInHandler
from tests.contract.pm.shortcut.fake.workspace import ShortcutWorkspace


class ShortcutStandIn:
    TOKEN: ClassVar[str] = "sc-standin-0123456789abcdef"

    def __init__(self, recording: Path) -> None:
        self.workspace = ShortcutWorkspace(recording)
        self.requests: List[Dict[str, JsonValue]] = []
        self.tokens: List[str] = []
        self._failures: List[int] = []
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}/api/v3"

    def record(self, method: str, path: str, body: Optional[Dict[str, JsonValue]], token: str) -> None:
        with self._lock:
            self.requests.append({"method": method, "path": path, "body": body})
            self.tokens.append(token)

    def take_failure(self) -> Optional[int]:
        with self._lock:
            return self._failures.pop(0) if self._failures else None

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), ShortcutStandInHandler)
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

    def forbid(self, from_state: str, to_state: str) -> None:
        self.workspace.forbid(from_state, to_state)

    def refuse_objectives(self) -> None:
        self.workspace.refuse_objectives()
