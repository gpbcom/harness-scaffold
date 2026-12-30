from __future__ import annotations

# Standard library imports
from socket import create_server, socket
from threading import Event, Thread
from typing import Optional


class CredentialServer:
    """A local HTTP server that asks for a credential on every request and accepts none."""

    def __init__(self) -> None:
        self.stopped = Event()
        self.thread: Optional[Thread] = None

    def _answer(self, connection: socket) -> None:
        connection.settimeout(5)
        received = b""
        while b"\r\n\r\n" not in received:
            chunk = connection.recv(4096)
            if not chunk:
                return
            received += chunk
        connection.sendall(
            b"HTTP/1.1 401 Unauthorized\r\n"
            b'WWW-Authenticate: Basic realm="hscaffold-test"\r\n'
            b"Content-Length: 0\r\n"
            b"Connection: close\r\n"
            b"\r\n"
        )

    def _serve(self, listener: socket) -> None:
        with listener:
            while not self.stopped.is_set():
                try:
                    connection, _ = listener.accept()
                except TimeoutError:
                    continue
                with connection:
                    self._answer(connection)

    def start(self) -> str:
        listener = create_server(("127.0.0.1", 0))
        listener.settimeout(0.1)
        port = listener.getsockname()[1]
        self.stopped.clear()
        self.thread = Thread(target=self._serve, args=(listener,), daemon=True)
        self.thread.start()
        return f"http://127.0.0.1:{port}/repo.git"

    def stop(self) -> None:
        self.stopped.set()
        if self.thread is not None:
            self.thread.join()
            self.thread = None
