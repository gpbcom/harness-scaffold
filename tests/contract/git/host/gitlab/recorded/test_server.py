from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab

CASSETTE = Path(__file__).resolve().parent / "cassette" / "sample.yaml"
PROJECT = "/api/v4/projects/hscaffold%2Fdemo"


def call(
    url: str, method: str = "GET", body: Optional[str] = None, token: Optional[str] = None
) -> Tuple[int, Dict[str, str], str]:
    headers = {"PRIVATE-TOKEN": token} if token is not None else {}
    request = Request(url, data=None if body is None else body.encode("utf-8"), method=method, headers=headers)
    try:
        with urlopen(request, timeout=10) as response:
            return response.status, dict(response.headers), response.read().decode("utf-8")
    except HTTPError as error:
        return error.code, dict(error.headers), error.read().decode("utf-8")


class TestRecordedGitLab:
    @pytest.fixture
    def server(self) -> Iterator[RecordedGitLab]:
        recorded = RecordedGitLab(CASSETTE)
        recorded.start()
        yield recorded
        recorded.stop()

    def test_the_url_is_a_loopback_address(self, server: RecordedGitLab) -> None:
        assert server.url.startswith("http://127.0.0.1:")

    def test_a_get_matches_whatever_the_order_of_its_query(self, server: RecordedGitLab) -> None:
        status, headers, body = call(f"{server.url}{PROJECT}/merge_requests?state=opened&source_branch=feature")
        assert status == 200
        assert json.loads(body) == [{"iid": 1}]
        assert "application/json" in headers["Content-Type"]
        assert server.unmatched == []
        assert server.received == [f"GET {PROJECT}/merge_requests?state=opened&source_branch=feature"]

    def test_a_post_body_is_recorded(self, server: RecordedGitLab) -> None:
        status, _, body = call(f"{server.url}{PROJECT}/merge_requests", "POST", '{"title": "x"}')
        assert status == 201
        assert json.loads(body) == {"iid": 2}
        assert server.bodies == ['{"title": "x"}']

    def test_a_response_sequence_repeats_its_last_response(self, server: RecordedGitLab) -> None:
        states = [json.loads(call(f"{server.url}{PROJECT}/pipelines/7")[2])["status"] for _ in range(3)]
        assert states == ["running", "success", "success"]

    def test_an_unmatched_request_gets_404_and_is_listed(self, server: RecordedGitLab) -> None:
        status, _, body = call(f"{server.url}{PROJECT}/nothing?a=1")
        assert status == 404
        assert json.loads(body) == {"message": "404 Not Found"}
        assert server.unmatched == [f"GET {PROJECT}/nothing?a=1"]

    def test_a_query_that_differs_does_not_match(self, server: RecordedGitLab) -> None:
        status, _, _ = call(f"{server.url}{PROJECT}/merge_requests?state=opened")
        assert status == 404
        assert len(server.unmatched) == 1

    def test_the_private_token_is_captured(self, server: RecordedGitLab) -> None:
        call(f"{server.url}{PROJECT}/pipelines/7", token="secret")
        call(f"{server.url}{PROJECT}/pipelines/7")
        assert server.tokens == ["secret", ""]

    def test_a_new_server_starts_its_sequences_again(self) -> None:
        for _ in range(2):
            recorded = RecordedGitLab(CASSETTE)
            recorded.start()
            try:
                assert json.loads(call(f"{recorded.url}{PROJECT}/pipelines/7")[2])["status"] == "running"
            finally:
                recorded.stop()

    def test_stopping_twice_is_safe(self) -> None:
        recorded = RecordedGitLab(CASSETTE)
        recorded.start()
        recorded.stop()
        recorded.stop()
