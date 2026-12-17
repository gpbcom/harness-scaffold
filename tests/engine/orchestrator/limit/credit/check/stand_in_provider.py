from __future__ import annotations

# Standard library imports
import threading
from http.server import ThreadingHTTPServer
from typing import Optional

# First-party imports
from tests.engine.orchestrator.limit.credit.check.rate_limit_handler import RateLimitHandler


class StandInProvider:
    def __init__(self, rate_per_minute: int) -> None:
        self.rate_per_minute = rate_per_minute
        self.accepted = 0
        self.rejected = 0
        self.peak_load = 0
        self.load = 0
        self._lock = threading.Lock()
        self._server: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        assert self._server is not None
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def begin(self, requests_per_minute: int) -> bool:
        with self._lock:
            if self.load + requests_per_minute > self.rate_per_minute:
                self.rejected += 1
                return False
            self.load += requests_per_minute
            self.accepted += 1
            self.peak_load = max(self.peak_load, self.load)
            return True

    def end(self, requests_per_minute: int) -> None:
        with self._lock:
            self.load -= requests_per_minute

    def listen(self) -> None:
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), RateLimitHandler)
        self._server.daemon_threads = True
        setattr(self._server, "provider", self)  # noqa: B010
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
