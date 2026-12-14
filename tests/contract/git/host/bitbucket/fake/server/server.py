from __future__ import annotations

# Standard library imports
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from tests.contract.git.host.bitbucket.fake.handler.handler import RecordedBitbucketHandler


class RecordedBitbucketServer:
    def __init__(self, recording: Path) -> None:
        data = yaml.safe_load(recording.read_text(encoding="utf-8"))
        assert isinstance(data, list)
        self.interactions: List[Dict[str, JsonValue]] = data
        self.received: List[Dict[str, JsonValue]] = []
        self._used: Set[int] = set()
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def _fill(self, value: JsonValue) -> JsonValue:
        if isinstance(value, str):
            return value.replace("{site}", self.url)
        if isinstance(value, list):
            return [self._fill(item) for item in value]
        if isinstance(value, dict):
            return {key: self._fill(item) for key, item in value.items()}
        return value

    def _matches(self, interaction: Dict[str, JsonValue], method: str, path: str, query: Dict[str, str]) -> bool:
        if interaction.get("method") != method or interaction.get("path") != path:
            return False
        wanted = interaction.get("query")
        if isinstance(wanted, dict):
            return all(query.get(key) == str(value) for key, value in wanted.items())
        return True

    def answer(
        self,
        method: str,
        path: str,
        query: Dict[str, str],
        headers: Dict[str, JsonValue],
        body: Optional[JsonValue],
    ) -> Tuple[int, Dict[str, str], Optional[JsonValue]]:
        with self._lock:
            self.received.append(
                {"method": method, "path": path, "query": dict(query), "headers": dict(headers), "body": body}
            )
            matching = [
                index
                for index, interaction in enumerate(self.interactions)
                if self._matches(interaction, method, path, query)
            ]
            if not matching:
                return 404, {}, {"type": "error", "error": {"message": "Not recorded."}}
            unused = [index for index in matching if index not in self._used]
            chosen = unused[0] if unused else matching[-1]
            self._used.add(chosen)
            interaction = self.interactions[chosen]
        status = interaction.get("status")
        recorded = interaction.get("headers")
        answer_headers: Dict[str, str] = {}
        if isinstance(recorded, dict):
            answer_headers = {key: str(self._fill(value)) for key, value in recorded.items()}
        payload = self._fill(interaction["body"]) if "body" in interaction else None
        return (status if isinstance(status, int) else 200), answer_headers, payload

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), RecordedBitbucketHandler)
        self._server.daemon_threads = True
        setattr(self._server, "recorded", self)  # noqa: B010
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
