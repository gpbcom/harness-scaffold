from __future__ import annotations

# Standard library imports
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.notion.server.handler import NotionHandler


class NotionStandIn:
    TOKEN: ClassVar[str] = "ntn_standin_secret_0123456789abcdef"
    DATABASE_ID: ClassVar[str] = "6f1c9a2e-0000-4000-8000-00000000d001"
    RECORDING: ClassVar[Path] = Path(__file__).resolve().parents[1] / "recording"

    def __init__(self, database: str = "database.json") -> None:
        self.database: Dict[str, JsonValue] = self._read(database)
        users = self._read("users.json")["results"]
        assert isinstance(users, list)
        self.users: List[Dict[str, JsonValue]] = [user for user in users if isinstance(user, dict)]
        self.bot: Dict[str, JsonValue] = self._read("bot.json")
        self.pages: Dict[str, Dict[str, JsonValue]] = {}
        self.calls: List[Tuple[str, str]] = []
        self.headers: List[Dict[str, str]] = []
        self.bodies: List[Dict[str, JsonValue]] = []
        self.rate_limited: int = 0
        self.server_errors: int = 0
        self.forbidden_moves: Dict[str, List[str]] = {}
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def _read(self, name: str) -> Dict[str, JsonValue]:
        loaded: Dict[str, JsonValue] = json.loads((self.RECORDING / name).read_text(encoding="utf-8"))
        return loaded

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), NotionHandler)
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
