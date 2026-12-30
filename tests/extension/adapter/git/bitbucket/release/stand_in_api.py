from __future__ import annotations

# Standard library imports
import json
from email.message import Message
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import ClassVar, Dict, List, NamedTuple, Optional, Sequence, Tuple
from urllib.parse import parse_qs

# Third-party imports
from pydantic import JsonValue

PartT = Tuple[str, Optional[str], bytes]


class StandInBitbucketApi:
    """A local HTTP server answering the Downloads and pipeline variables of one Bitbucket repository."""

    DOWNLOADS: ClassVar[str] = "/repositories/acme/demo/downloads"
    VARIABLES: ClassVar[str] = "/repositories/acme/demo/pipelines_config/variables"

    class Upload(NamedTuple):
        content_type: str
        authorisation: str
        boundary: bytes
        parts: List[PartT]

    def __init__(
        self,
        downloads: Sequence[str] = (),
        variables: Sequence[str] = (),
        refusals: Optional[Dict[str, int]] = None,
        page_size: int = 2,
    ) -> None:
        self.downloads = list(downloads)
        self.variables = list(variables)
        self.refusals = dict(refusals or {})
        self.page_size = page_size
        self.requests: List[Tuple[str, str]] = []
        self.uploads: List[StandInBitbucketApi.Upload] = []
        self.server: Optional[ThreadingHTTPServer] = None

    @property
    def url(self) -> str:
        assert self.server is not None
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def _page(self, path: str, query: str, values: List[JsonValue]) -> JsonValue:
        number = int(parse_qs(query).get("page", ["1"])[0])
        end = number * self.page_size
        page: Dict[str, JsonValue] = {"values": values[end - self.page_size : end], "page": number}
        if end < len(values):
            page["next"] = f"{self.url}{path}?page={number + 1}"
        return page

    def _parts(self, content_type: str, body: bytes) -> Tuple[bytes, List[PartT]]:
        header = Message()
        header["Content-Type"] = content_type
        boundary = str(header.get_param("boundary", "")).encode("ascii")
        chunks = body.split(b"--" + boundary)
        if not boundary or len(chunks) < 3 or chunks[0] or chunks[-1] not in (b"--", b"--\r\n"):
            return boundary, []
        parts: List[PartT] = []
        for chunk in chunks[1:-1]:
            head, separator, content = chunk.partition(b"\r\n\r\n")
            if not head.startswith(b"\r\n") or not separator or not content.endswith(b"\r\n"):
                return boundary, []
            described = Message()
            for line in head[2:].decode("utf-8").split("\r\n"):
                name, _, value = line.partition(":")
                described[name] = value.strip()
            field = str(described.get_param("name", "", header="content-disposition"))
            parts.append((field, described.get_filename(), content[:-2]))
        return boundary, parts

    def _get(self, target: str) -> Tuple[int, JsonValue]:
        path, _, query = target.partition("?")
        if path.rstrip("/") == self.DOWNLOADS:
            return 200, self._page(path, query, [{"name": name} for name in self.downloads])
        if path.rstrip("/") == self.VARIABLES:
            return 200, self._page(path, query, [{"key": key, "secured": True} for key in self.variables])
        return 404, {"type": "error", "error": {"message": "Resource not found"}}

    def _post(self, target: str, content_type: str, authorisation: str, body: bytes) -> Tuple[int, JsonValue]:
        if target.rstrip("/") != self.DOWNLOADS:
            return 404, {"type": "error", "error": {"message": "Resource not found"}}
        boundary, parts = self._parts(content_type, body)
        if not parts:
            return 400, {"type": "error", "error": {"message": "Not a multipart body"}}
        self.uploads.append(self.Upload(content_type, authorisation, boundary, parts))
        names = [filename for _, filename, _ in parts if filename]
        for name in names:
            if name in self.refusals:
                return self.refusals[name], {"type": "error", "error": {"message": "Refused"}}
        self.downloads.extend(names)
        return 201, None

    def uploaded_names(self) -> List[Optional[str]]:
        return [filename for upload in self.uploads for _, filename, _ in upload.parts]

    def listen(self) -> None:
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                stand_in.requests.append(("GET", self.path))
                self._answer(*stand_in._get(self.path))

            def do_POST(self) -> None:
                stand_in.requests.append(("POST", self.path))
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                content_type = self.headers.get("Content-Type", "")
                authorisation = self.headers.get("Authorization", "")
                self._answer(*stand_in._post(self.path, content_type, authorisation, body))

            def log_message(self, format: str, *args: str) -> None:
                return

            def _answer(self, status: int, answered: JsonValue) -> None:
                body = b"" if answered is None else json.dumps(answered).encode("utf-8")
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
