from __future__ import annotations

import json
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread
from typing import Dict, List, Optional, Tuple

Received = Tuple[str, Dict[str, str], bytes]


class StandInCollector:
    """An HTTP server on 127.0.0.1, in a thread, that keeps what it receives and answers late or with a status."""

    def __init__(self, status: int = 204, delay_s: float = 0.0) -> None:
        self.status = status
        self.delay_s = delay_s
        self.requests: List[Received] = []
        self.server: Optional[ThreadingHTTPServer] = None
        self.address = ""
        self.lock = Lock()

    @staticmethod
    def closed_address() -> str:
        """Give the address of a local port where nothing listens."""
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        return f"http://127.0.0.1:{port}"

    def start(self) -> str:
        """Listen on a free port and give the address."""
        collector = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length)
                with collector.lock:
                    collector.requests.append((self.command, dict(self.headers.items()), body))
                time.sleep(collector.delay_s)
                self.send_response(collector.status)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()
        self.address = f"http://127.0.0.1:{self.server.server_address[1]}"
        return self.address

    def close(self) -> None:
        """Stop listening."""
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def events(self) -> List[Dict[str, str]]:
        """Give the events of every body received, in the order received."""
        events: List[Dict[str, str]] = []
        with self.lock:
            received = list(self.requests)
        for _method, _headers, body in received:
            events.extend(json.loads(body.decode("utf-8"))["events"])
        return events

    def text(self) -> str:
        """Give every header and every body received, as one text."""
        with self.lock:
            received = list(self.requests)
        parts: List[str] = []
        for method, headers, body in received:
            parts.append(method)
            parts.extend(f"{name}: {value}" for name, value in headers.items())
            parts.append(body.decode("utf-8", errors="replace"))
        return "\n".join(parts)
