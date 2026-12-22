from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from types import TracebackType
from typing import Dict, List, Optional, Tuple, Type


class StandInRelease:
    """A local HTTP server that serves the GitHub release paths of a folder and records every request."""

    def __init__(self, folder: Path, latest: str) -> None:
        self.folder = folder
        self.latest = latest
        self.requests: List[Tuple[str, Dict[str, str]]] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def url(self) -> str:
        """Return the base URL of the releases on the running server."""
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}/releases"

    def __enter__(self) -> StandInRelease:
        self.start()
        return self

    def __exit__(
        self,
        error_type: Optional[Type[BaseException]],
        error: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        self.close()

    def _file(self, path: str) -> Optional[Path]:
        """Return the file a request path names, or None for any other path."""
        parts = path.split("?")[0].split("/")
        if parts[:2] != ["", "releases"] or len(parts) < 5:
            return None
        if parts[2:4] == ["latest", "download"] and len(parts) == 5:
            tag, name = self.latest, parts[4]
        elif parts[2] == "download" and len(parts) == 5:
            tag, name = parts[3], parts[4]
        else:
            return None
        if tag in ("", ".", "..") or name in ("", ".", "..") or "\\" in tag + name:
            return None
        target = self.folder / tag / name
        return target if target.is_file() else None

    def start(self) -> None:
        """Serve on a free port of 127.0.0.1 from a thread."""
        release = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                release.requests.append((self.path, {key.lower(): value for key, value in self.headers.items()}))
                target = release._file(self.path)
                body = target.read_bytes() if target is not None else b"Not found"
                self.send_response(200 if target is not None else 404)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: str) -> None:
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        """Stop the server and free its port."""
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def archive_requests(self) -> List[str]:
        """Return the request paths that end in ``.tar.gz`` or ``.zip``."""
        return [path for path, _ in self.requests if path.endswith((".tar.gz", ".zip"))]
