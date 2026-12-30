from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import ClassVar, Dict, List, Optional, Set, Tuple
from urllib.parse import unquote

# Third-party imports
from pydantic import JsonValue


class StandInGitLabApi:
    """A local HTTP server answering the release, package and variable endpoints of GitLab's REST API.

    Attributes:
        PROJECT (ClassVar[List[str]]): The path segments of the project ``hscaffold/demo``.
        releases (Dict[str, str]): The description of each release, by tag.
        links (Dict[str, List[Dict[str, str]]]): The asset links of each release, by tag.
        packages (Dict[str, bytes]): The bytes of each package file, by ``<package>/<version>/<file>``.
        variables (Set[str]): The names of the CI/CD variables.
        refused_uploads (Set[str]): The file names whose upload is refused.
        refused_links (Set[str]): The file names whose link is refused.
        requests (List[Tuple[str, str, Optional[str], Optional[str], bytes]]): The method, path, token, content type
            and body of every request.
        server (Optional[ThreadingHTTPServer]): The server while it listens.
    """

    PROJECT: ClassVar[List[str]] = ["api", "v4", "projects", "hscaffold/demo"]

    def __init__(self) -> None:
        self.releases: Dict[str, str] = {}
        self.links: Dict[str, List[Dict[str, str]]] = {}
        self.packages: Dict[str, bytes] = {}
        self.variables: Set[str] = set()
        self.refused_uploads: Set[str] = set()
        self.refused_links: Set[str] = set()
        self.requests: List[Tuple[str, str, Optional[str], Optional[str], bytes]] = []
        self.server: Optional[ThreadingHTTPServer] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _release(self, tag: str) -> Dict[str, JsonValue]:
        links: List[JsonValue] = [dict(link) for link in self.links[tag]]
        return {"tag_name": tag, "description": self.releases[tag], "assets": {"links": links}}

    def _add_release(self, sent: Dict[str, str]) -> Tuple[int, JsonValue]:
        tag = sent["tag_name"]
        if tag in self.releases:
            return 409, {"message": "Release already exists"}
        self.releases[tag] = sent.get("description", "")
        self.links[tag] = []
        return 201, self._release(tag)

    def _add_link(self, tag: str, sent: Dict[str, str]) -> Tuple[int, JsonValue]:
        name = sent["name"]
        if name in self.refused_links or any(link["name"] == name for link in self.links[tag]):
            return 400, {"message": "Name has already been taken"}
        self.links[tag].append(dict(sent))
        return 201, dict(sent)

    def _answer(self, method: str, path: str, body: bytes) -> Tuple[int, JsonValue]:
        parts = [unquote(part) for part in path.partition("?")[0].strip("/").split("/")]
        missing: Tuple[int, JsonValue] = (404, {"message": "404 Not Found"})
        if parts[: len(self.PROJECT)] != self.PROJECT:
            return missing
        rest = parts[len(self.PROJECT) :]
        match (method, rest):
            case ("POST", ["releases"]):
                return self._add_release(json.loads(body))
            case ("GET", ["releases", tag]) if tag in self.releases:
                return 200, self._release(tag)
            case ("GET", ["releases", tag, "assets", "links"]) if tag in self.releases:
                return 200, [dict(link) for link in self.links[tag]]
            case ("POST", ["releases", tag, "assets", "links"]) if tag in self.releases:
                return self._add_link(tag, json.loads(body))
            case ("PUT", ["packages", "generic", package, version, name]):
                if name in self.refused_uploads:
                    return 403, {"message": "403 Forbidden"}
                self.packages[f"{package}/{version}/{name}"] = body
                return 201, {"message": "201 Created"}
            case ("GET", ["variables", name]) if name in self.variables:
                return 200, {"key": name, "value": "hidden"}
            case _:
                return missing

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def url(self) -> str:
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def add_release(self, tag: str, notes: str, linked: Optional[List[str]] = None) -> None:
        self.releases[tag] = notes
        self.links[tag] = [{"name": name, "url": f"https://example.org/{name}"} for name in linked or []]

    def sent(self, method: str) -> List[str]:
        return [path for verb, path, _, _, _ in self.requests if verb == method]

    def listen(self) -> None:
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self._reply("GET")

            def do_POST(self) -> None:
                self._reply("POST")

            def do_PUT(self) -> None:
                self._reply("PUT")

            def log_message(self, format: str, *args: str) -> None:
                return

            def _reply(self, method: str) -> None:
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                token = self.headers.get("PRIVATE-TOKEN")
                stand_in.requests.append((method, self.path, token, self.headers.get("Content-Type"), body))
                status, answered = stand_in._answer(method, self.path, body)
                encoded = json.dumps(answered).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
