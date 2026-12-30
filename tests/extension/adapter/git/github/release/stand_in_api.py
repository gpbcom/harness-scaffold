from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import ClassVar, Dict, List, Optional, Set, Tuple
from urllib.parse import parse_qs, unquote, urlsplit

# Third-party imports
from pydantic import JsonValue


class GitHubStandInApi:
    """A local HTTP server answering the release, asset upload and secret endpoints of GitHub's REST API.

    Notes:
        - The upload address of a release is on the server's own host, as on GitHub Enterprise Server.
    """

    REPOSITORY_PATH: ClassVar[str] = "/api/v3/repos/octo/demo"
    UPLOAD_PATH: ClassVar[str] = "/api/uploads/repos/octo/demo/releases"

    def __init__(self) -> None:
        self.releases: Dict[str, Dict[str, JsonValue]] = {}
        self.assets: Dict[str, Dict[str, bytes]] = {}
        self.secrets: Set[str] = set()
        self.refused: Set[str] = set()
        self.requests: List[Tuple[str, str]] = []
        self.uploads: List[str] = []
        self.content_types: List[str] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def site(self) -> str:
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def add_release(self, tag: str, notes: str, files: Optional[Dict[str, bytes]] = None) -> None:
        self.releases[tag] = {"id": len(self.releases) + 1, "tag_name": tag, "name": tag, "body": notes}
        self.assets[tag] = dict(files or {})

    def posted(self) -> List[str]:
        return [path for method, path in self.requests if method == "POST"]

    def answer(self, method: str, target: str, content_type: str, sent: bytes) -> Tuple[int, JsonValue]:
        parts = urlsplit(target)
        self.requests.append((method, parts.path))
        if parts.path.startswith(f"{self.UPLOAD_PATH}/"):
            return self._upload(method, parts.path, parts.query, content_type, sent)
        path = parts.path.removeprefix(self.REPOSITORY_PATH)
        if method == "GET" and path.startswith("/releases/tags/"):
            tag = unquote(path.removeprefix("/releases/tags/"))
            if tag in self.releases:
                return 200, self._shown(tag)
        if method == "POST" and path == "/releases":
            body = json.loads(sent)
            tag = body["tag_name"]
            if tag in self.releases:
                return 422, {"message": "Validation Failed", "errors": [{"code": "already_exists"}]}
            self.add_release(tag, body["body"])
            self.releases[tag]["name"] = body["name"]
            return 201, self._shown(tag)
        for tag, release in self.releases.items():
            if method == "GET" and path == f"/releases/{release['id']}/assets":
                page = parse_qs(parts.query).get("page", ["1"])[0]
                return 200, [{"name": name} for name in self.assets[tag]] if page == "1" else []
        if method == "GET" and path.startswith("/actions/secrets/"):
            name = path.removeprefix("/actions/secrets/")
            if name in self.secrets:
                return 200, {"name": name}
        return 404, {"message": "Not Found"}

    def listen(self) -> None:
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self._answer("GET")

            def do_POST(self) -> None:
                self._answer("POST")

            def log_message(self, format: str, *args: str) -> None:
                return

            def _answer(self, method: str) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                sent = self.rfile.read(length) if length else b""
                status, answered = stand_in.answer(method, self.path, self.headers.get("Content-Type", ""), sent)
                body = json.dumps(answered).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def _shown(self, tag: str) -> Dict[str, JsonValue]:
        release = self.releases[tag]
        return {
            **release,
            "upload_url": f"{self.site}{self.UPLOAD_PATH}/{release['id']}/assets{{?name,label}}",
            "assets": [{"name": name} for name in self.assets[tag]],
        }

    def _upload(self, method: str, path: str, query: str, content_type: str, sent: bytes) -> Tuple[int, JsonValue]:
        name = parse_qs(query).get("name", [""])[0]
        for tag, release in self.releases.items():
            if method != "POST" or path != f"{self.UPLOAD_PATH}/{release['id']}/assets" or not name:
                continue
            self.uploads.append(name)
            self.content_types.append(content_type)
            if name in self.refused or name in self.assets[tag]:
                return 422, {"message": "Validation Failed"}
            self.assets[tag][name] = sent
            return 201, {"name": name}
        return 404, {"message": "Not Found"}
