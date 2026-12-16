from __future__ import annotations

# Standard library imports
import copy
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.trello.server.handler import RecordedApiHandler


class TrelloStandIn:
    KEY: ClassVar[str] = "stand-in-key-7c1f0e"
    TOKEN: ClassVar[str] = "stand-in-token-93ab52d4"
    BOARD_NAME: ClassVar[str] = "Harness roadmap"
    LISTS: ClassVar[Tuple[str, ...]] = ("Backlog", "Ready", "Planned", "Running", "In review", "Done")
    MEMBERS: ClassVar[Tuple[Tuple[str, str, str], ...]] = (
        ("account-a", "Account A", "accounta"),
        ("account-b", "Account B", "accountb"),
    )
    ADDRESS_CHARS_MAX: ClassVar[int] = 2048
    RECORDING: ClassVar[Path] = Path(__file__).resolve().parent.parent / "recording" / "trello-api.json"

    def __init__(self, lists: Optional[Sequence[str]] = None, board: bool = True, write: bool = True) -> None:
        self.write = write
        self.board_name: Optional[str] = self.BOARD_NAME if board else None
        names = list(self.LISTS if lists is None else lists)
        self.lists: List[Dict[str, JsonValue]] = []
        if board:
            for name in names:
                self.add_list(name)
        self.labels: List[Dict[str, JsonValue]] = []
        self.cards: Dict[str, Dict[str, JsonValue]] = {}
        self.card_members: Dict[str, List[str]] = {}
        self.card_labels: Dict[str, List[str]] = {}
        self.attachment_store: Dict[str, List[Dict[str, JsonValue]]] = {}
        self.calls: List[Tuple[str, str]] = []
        self.authorizations: List[str] = []
        self.bodies: List[str] = []
        self.forms: List[Dict[str, str]] = []
        self.cut_answers = 0
        self.not_json = 0
        self.lock = threading.Lock()
        self.forbidden_lists: List[str] = []
        self.rate_limited = 0
        self.credentials_refused = False
        self.recording: Dict[str, JsonValue] = json.loads(self.RECORDING.read_text(encoding="utf-8"))
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}/1"

    def template(self, route: str) -> Dict[str, JsonValue]:
        found = copy.deepcopy(self.recording[route])
        assert isinstance(found, dict)
        return found

    def list_template(self, route: str) -> Dict[str, JsonValue]:
        found = copy.deepcopy(self.recording[route])
        assert isinstance(found, list)
        first = found[0]
        assert isinstance(first, dict)
        return first

    def add_list(self, name: str) -> None:
        self.lists.append({"id": f"list-{len(self.lists) + 1}", "name": name, "closed": False, "idBoard": "board-1"})

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), RecordedApiHandler)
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

    def forbid_move(self, to_list: str) -> None:
        self.forbidden_lists.append(to_list)

    def rate_limit(self, times: int) -> None:
        self.rate_limited = times

    def cut_answer(self, times: int = 1) -> None:
        self.cut_answers = times

    def answer_not_json(self, times: int = 1) -> None:
        self.not_json = times

    def refuse_credentials(self) -> None:
        self.credentials_refused = True

    def card(self, card_id: str) -> Dict[str, JsonValue]:
        stored = dict(self.cards[card_id])
        stored["idMembers"] = list(self.card_members[card_id])
        stored["idLabels"] = list(self.card_labels[card_id])
        return stored

    def list_names(self) -> List[str]:
        return [str(item["name"]) for item in self.lists if not item["closed"]]

    def attachments(self, card_id: str) -> List[str]:
        return [str(item["url"]) for item in self.attachment_store.get(card_id, [])]
