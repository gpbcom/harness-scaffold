from __future__ import annotations

# Standard library imports
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import List, Optional, Tuple


class RecordingServer:
    """A local HTTP server on ``127.0.0.1`` that records every request and answers scripted statuses.

    Attributes:
        answers (List[Tuple[int, bytes]]): The status and body of the next answers, in order, then ``201`` and ``{}``.
        requests (List[Tuple[str, str, Optional[str], Optional[str], bytes]]): The method, path, content type,
            authorisation and body of every request.
        server (Optional[ThreadingHTTPServer]): The server while it listens.
    """

    def __init__(self) -> None:
        self.answers: List[Tuple[int, bytes]] = []
        self.requests: List[Tuple[str, str, Optional[str], Optional[str], bytes]] = []
        self.server: Optional[ThreadingHTTPServer] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def port(self) -> int:
        assert self.server is not None
        return int(self.server.server_address[1])

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def script(self, status: int, body: bytes = b"{}") -> None:
        self.answers.append((status, body))

    def received(self, method: str, path: str, headers: List[Optional[str]], body: bytes) -> Tuple[int, bytes]:
        self.requests.append((method, path, headers[0], headers[1], body))
        return self.answers.pop(0) if self.answers else (201, b"{}")

    def sent(self) -> List[str]:
        return [f"{method} {path}" for method, path, _, _, _ in self.requests]

    def listen(self) -> None:
        recorder = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self._reply()

            def do_POST(self) -> None:
                self._reply()

            def do_PUT(self) -> None:
                self._reply()

            def log_message(self, format: str, *args: str) -> None:
                return

            def _reply(self) -> None:
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                headers = [self.headers.get("Content-Type"), self.headers.get("Authorization")]
                status, answered = recorder.received(self.command, self.path, headers, body)
                self.send_response(status)
                self.send_header("Content-Length", str(len(answered)))
                self.end_headers()
                self.wfile.write(answered)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
