from __future__ import annotations

# Standard library imports
import asyncio
import inspect
import logging
from typing import Iterator, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.http.git import GitHostClient
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from tests.extension.adapter.http.git.upload.client import UploadingClient
from tests.extension.adapter.http.git.upload.server import RecordingServer

OPERATION = "upload-release-asset"
CONTENT_TYPE = "application/zip"
DATA = bytes(range(256)) * 64 + b"\r\n\x00"


class TestUpload:
    @pytest.fixture
    def server(self) -> Iterator[RecordingServer]:
        server = RecordingServer()
        server.listen()
        yield server
        server.close()

    @pytest.fixture
    def client(self, server: RecordingServer) -> UploadingClient:
        return UploadingClient(server.url)

    @pytest.mark.parametrize("method", ["request", "upload"])
    def test_the_request_and_the_upload_of_the_client_are_coroutine_functions(self, method: str) -> None:
        assert inspect.iscoroutinefunction(getattr(GitHostClient, method))

    @pytest.mark.parametrize("method", ["POST", "PUT"])
    def test_the_bytes_arrive_unchanged_with_their_content_type_and_the_token(
        self, server: RecordingServer, client: UploadingClient, method: str
    ) -> None:
        asyncio.run(client.upload(OPERATION, method, f"{server.url}/assets?name=pack.zip", CONTENT_TYPE, DATA))

        assert server.requests == [
            (method, "/assets?name=pack.zip", CONTENT_TYPE, f"Bearer {UploadingClient.TOKEN}", DATA)
        ]

    def test_a_listed_upload_host_receives_the_bytes_and_the_token(
        self, server: RecordingServer, client: UploadingClient
    ) -> None:
        asyncio.run(client.upload(OPERATION, "POST", f"http://localhost:{server.port}/assets", CONTENT_TYPE, DATA))

        assert server.requests == [("POST", "/assets", CONTENT_TYPE, f"Bearer {UploadingClient.TOKEN}", DATA)]

    def test_the_json_answer_is_decoded(self, server: RecordingServer, client: UploadingClient) -> None:
        server.script(201, b'{"id": 7, "name": "pack.zip"}')

        answer = asyncio.run(client.upload(OPERATION, "POST", f"{server.url}/assets", CONTENT_TYPE, DATA))

        assert answer == {"id": 7, "name": "pack.zip"}

    def test_an_empty_answer_gives_none(self, server: RecordingServer, client: UploadingClient) -> None:
        server.script(200, b"")

        assert asyncio.run(client.upload(OPERATION, "PUT", f"{server.url}/assets", CONTENT_TYPE, DATA)) is None

    @pytest.mark.parametrize(
        "url",
        [
            "http://other.example.invalid/assets",
            "http://127.0.0.2:{port}/assets",
            "http://127.0.0.1.example.invalid:{port}/assets",
            "http://localhost.example.invalid:{port}/assets",
            "http://127.0.0.1:{port}@other.example.invalid/assets",
            "https://127.0.0.1:{port}/assets",
            "https://localhost:{port}/assets",
            "ftp://127.0.0.1:{port}/assets",
            "file:///assets",
            "/assets",
        ],
    )
    def test_another_host_or_scheme_is_refused_before_anything_is_sent(
        self, server: RecordingServer, client: UploadingClient, url: str
    ) -> None:
        with pytest.raises(SEGitHostRefusedError):
            asyncio.run(client.upload(OPERATION, "POST", url.format(port=server.port), CONTENT_TYPE, DATA))

        assert server.sent() == []
        assert client.requests_sent == 0

    @pytest.mark.parametrize(
        ("status", "error_type"),
        [
            (401, SEGitHostUnauthorizedError),
            (403, SEGitHostRefusedError),
            (404, SEGitHostNotFoundError),
            (422, SEGitHostRefusedError),
            (429, SEGitHostRateLimitedError),
            (500, SEGitHostUnreachableError),
            (503, SEGitHostUnreachableError),
        ],
    )
    def test_an_answer_that_is_no_success_raises_the_error_of_a_request(
        self, server: RecordingServer, client: UploadingClient, status: int, error_type: Type[SEGitHostError]
    ) -> None:
        server.script(status, b'{"message": "no"}')

        with pytest.raises(error_type):
            asyncio.run(client.upload(OPERATION, "POST", f"{server.url}/assets", CONTENT_TYPE, DATA))

        assert server.sent() == ["POST /assets"]

    @pytest.mark.parametrize("status", [201, 422])
    def test_neither_the_token_nor_the_bytes_are_logged(
        self, server: RecordingServer, client: UploadingClient, caplog: pytest.LogCaptureFixture, status: int
    ) -> None:
        body = b"never-logged-body"
        server.script(status)
        caplog.set_level(logging.DEBUG)

        if status == 201:
            asyncio.run(client.upload(OPERATION, "POST", f"{server.url}/assets", CONTENT_TYPE, body))
        else:
            with pytest.raises(SEGitHostRefusedError):
                asyncio.run(client.upload(OPERATION, "POST", f"{server.url}/assets", CONTENT_TYPE, body))

        assert OPERATION in caplog.text
        assert UploadingClient.TOKEN not in caplog.text
        assert body.decode("ascii") not in caplog.text
