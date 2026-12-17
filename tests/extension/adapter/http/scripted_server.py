from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Dict, List, Optional, Tuple

Answer = Tuple[int, Dict[str, str], bytes]


class ScriptedServer:
    def __init__(self, answers: List[Answer]) -> None:
        self.answers = list(answers)
        self.received: List[str] = []
        self.server: Optional[ThreadingHTTPServer] = None

    def listen(self) -> str:
        script = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                script.received.append(self.headers.get("Authorization", ""))
                status, headers, body = script.answers.pop(0)
                self.send_response(status)
                for name, value in {"Content-Length": str(len(body)), **headers}.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
