from __future__ import annotations

# Standard library imports
from contextlib import suppress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread
from types import TracebackType
from typing import Dict, List, Optional, Tuple, Type

Answer = Tuple[int, List[Tuple[str, str]], bytes, float, Optional[int]]
Received = Tuple[str, str, Dict[str, str], bytes]


class StandInServer:
    """A local HTTP server that answers each path as scripted and records each request.

    Attributes:
        requests (List[Received]): Method, path with its query, lower-cased headers and body of each request.
    """

    def __init__(self) -> None:
        self.requests: List[Received] = []
        self._answers: Dict[str, Answer] = {}
        self._stopping = Event()
        server = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                server._answer(self)

            def do_POST(self) -> None:
                server._answer(self)

            def do_PUT(self) -> None:
                server._answer(self)

            def do_PATCH(self) -> None:
                server._answer(self)

            def do_DELETE(self) -> None:
                server._answer(self)

            def do_HEAD(self) -> None:
                server._answer(self)

            def log_message(self, format: str, *args: str) -> None:
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = False
        self._thread = Thread(target=self._server.serve_forever, kwargs={"poll_interval": 0.05})

    def __enter__(self) -> StandInServer:
        self._thread.start()
        return self

    def __exit__(
        self,
        error_type: Optional[Type[BaseException]],
        error: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        self._stopping.set()
        self._server.shutdown()
        self._server.server_close()
        self._thread.join()

    ############################
    # Internal Helpers Methods #
    ############################

    def _answer(self, handler: BaseHTTPRequestHandler) -> None:
        headers = {name.lower(): value for name, value in handler.headers.items()}
        body = handler.rfile.read(int(headers.get("content-length", "0")))
        self.requests.append((handler.command, handler.path, headers, body))
        path = handler.path.split("?", 1)[0]
        status, answer_headers, answer, delay_s, length = self._answers.get(path, (404, [], b"", 0.0, None))
        self._stopping.wait(delay_s)
        handler.close_connection = True
        with suppress(OSError):
            handler.send_response(status)
            for name, value in answer_headers:
                handler.send_header(name, value)
            handler.send_header("Content-Length", str(len(answer) if length is None else length))
            handler.end_headers()
            if handler.command != "HEAD":
                handler.wfile.write(answer)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def script(
        self,
        path: str,
        status: int = 200,
        headers: Optional[List[Tuple[str, str]]] = None,
        body: bytes = b"",
        delay_s: float = 0.0,
        length: Optional[int] = None,
    ) -> None:
        """Script the answer of a path; a ``length`` larger than the body cuts the answer."""
        self._answers[path] = (status, headers or [], body, delay_s, length)
