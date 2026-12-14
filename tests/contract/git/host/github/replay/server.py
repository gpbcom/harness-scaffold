from __future__ import annotations

# Standard library imports
import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.contract.git.host.github.replay.handler import GitHubReplayHandler


class GitHubReplay:
    def __init__(self, exchanges: List[Dict[str, JsonValue]]) -> None:
        self.exchanges = exchanges
        self.requests: List[Dict[str, JsonValue]] = []
        self.unmatched: List[str] = []
        self._used: Set[int] = set()
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def site(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    @staticmethod
    def load(name: str) -> List[Dict[str, JsonValue]]:
        path = Path(__file__).resolve().parent.parent / "recording" / f"{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(data, list)
        return data

    def _fill(self, value: JsonValue) -> JsonValue:
        if isinstance(value, str):
            return value.replace("{site}", self.site)
        if isinstance(value, list):
            return [self._fill(item) for item in value]
        if isinstance(value, dict):
            return {key: self._fill(item) for key, item in value.items()}
        return value

    def _matches(self, exchange: Dict[str, JsonValue], method: str, path: str, query: Dict[str, str]) -> bool:
        if exchange.get("method") != method or exchange.get("path") != path:
            return False
        wanted = exchange.get("query")
        if isinstance(wanted, dict):
            return all(query.get(key) == value for key, value in wanted.items())
        return True

    def answer(
        self, method: str, path: str, query: Dict[str, str], body: Optional[JsonValue], authorization: Optional[str]
    ) -> Tuple[int, Dict[str, str], Optional[JsonValue]]:
        with self._lock:
            self.requests.append(
                {"method": method, "path": path, "query": dict(query), "body": body, "authorization": authorization}
            )
            for index, exchange in enumerate(self.exchanges):
                repeat = exchange.get("repeat") is True
                if (index in self._used and not repeat) or not self._matches(exchange, method, path, query):
                    continue
                self._used.add(index)
                status = exchange.get("status")
                recorded = exchange.get("headers")
                headers = {}
                if isinstance(recorded, dict):
                    headers = {key: str(self._fill(value)) for key, value in recorded.items()}
                payload = self._fill(exchange["body"]) if "body" in exchange else None
                return (status if isinstance(status, int) else 200), headers, payload
            self.unmatched.append(f"{method} {path}")
        return 501, {}, {"message": "Not recorded."}

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), GitHubReplayHandler)
        self._server.daemon_threads = True
        setattr(self._server, "replay", self)  # noqa: B010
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
