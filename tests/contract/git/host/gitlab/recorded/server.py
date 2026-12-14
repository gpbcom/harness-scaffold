from __future__ import annotations

# Standard library imports
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import parse_qsl

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from tests.contract.git.host.gitlab.recorded.handler import RecordedHandler


class RecordedGitLab:
    def __init__(self, cassette: Path) -> None:
        loaded = yaml.safe_load(cassette.read_text(encoding="utf-8")) or {}
        self.interactions: List[Dict[str, JsonValue]] = list(loaded.get("interactions", []))
        self.received: List[str] = []
        self.tokens: List[str] = []
        self.bodies: List[str] = []
        self.unmatched: List[str] = []
        self._served: Dict[int, int] = {}
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    @staticmethod
    def _mapping(value: JsonValue) -> Dict[str, JsonValue]:
        return value if isinstance(value, dict) else {}

    @staticmethod
    def _status(response: Dict[str, JsonValue]) -> int:
        status = response.get("status", 200)
        return status if isinstance(status, int) else 200

    def _matches(self, interaction: Dict[str, JsonValue], method: str, path: str, query: Dict[str, str]) -> bool:
        if interaction.get("method") != method or interaction.get("path") != path:
            return False
        wanted = interaction.get("query")
        expected = {} if wanted is None else {key: str(value) for key, value in self._mapping(wanted).items()}
        if any(query.get(key) != value for key, value in expected.items()):
            return False
        return set(query) - set(expected) <= {"per_page", "page", "sort", "order_by"}

    def answer(
        self, method: str, path: str, raw_query: str, body: str, token: str
    ) -> Tuple[int, Dict[str, str], bytes]:
        written = f"{method} {path}" + (f"?{raw_query}" if raw_query else "")
        query = dict(parse_qsl(raw_query, keep_blank_values=True))
        with self._lock:
            self.received.append(written)
            self.tokens.append(token)
            self.bodies.append(body)
            for index, interaction in enumerate(self.interactions):
                if not self._matches(interaction, method, path, query):
                    continue
                listed = interaction.get("responses")
                responses = listed if isinstance(listed, list) and listed else [{}]
                turn = self._served.get(index, 0)
                self._served[index] = turn + 1
                response = self._mapping(responses[min(turn, len(responses) - 1)])
                headers = {str(key): str(value) for key, value in self._mapping(response.get("headers")).items()}
                if "body" not in response:
                    return self._status(response), headers, b""
                headers["Content-Type"] = "application/json"
                return self._status(response), headers, json.dumps(response["body"]).encode("utf-8")
            self.unmatched.append(written)
        return 404, {"Content-Type": "application/json"}, json.dumps({"message": "404 Not Found"}).encode("utf-8")

    def start(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), RecordedHandler)
        self._server.daemon_threads = True
        setattr(self._server, "recorded", self)  # noqa: B010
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
