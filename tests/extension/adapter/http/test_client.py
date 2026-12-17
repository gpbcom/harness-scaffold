from __future__ import annotations

import logging
import socket
from typing import Callable, Dict, Iterator, List, Tuple

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.extension.adapter.http.sample_client import SampleClient
from tests.extension.adapter.http.scripted_server import Answer, ScriptedServer

Serve = Callable[..., Tuple[SampleClient, ScriptedServer]]
TOKEN = "sample-token-123"
LIMITED: Answer = (429, {"Retry-After": "0"}, b"")


class TestHttpClient:
    @pytest.fixture
    def store(self) -> CredentialStore:
        return CredentialStore(environment={"HSCAFFOLD_LINEAR_TOKEN": TOKEN}, backend=StandInKeyring(), masks=[])

    @pytest.fixture
    def serve(self, store: CredentialStore) -> Iterator[Serve]:
        servers: List[ScriptedServer] = []

        def start(*answers: Answer) -> Tuple[SampleClient, ScriptedServer]:
            server = ScriptedServer(list(answers))
            servers.append(server)
            return SampleClient(server.listen() + "/", store), server

        yield start
        for server in servers:
            server.close()

    def test_the_token_is_read_once_and_every_request_is_counted(self, serve: Serve) -> None:
        client, server = serve((200, {}, b"1"), (200, {}, b"2"))
        assert client.token is None
        assert [client.read(), client.read()] == [1, 2]
        assert client.token == TOKEN
        assert server.received == [TOKEN, TOKEN]
        assert client.requests_sent == 2

    def test_a_missing_token_is_unauthorized_before_any_request(self, serve: Serve) -> None:
        client, server = serve()
        client.store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            client.read()
        assert raised.value.cause == "No linear token in HSCAFFOLD_LINEAR_TOKEN nor in the keyring."
        assert raised.value.action == "Run hscaffold credentials set linear, or set HSCAFFOLD_LINEAR_TOKEN."
        assert server.received == []

    def test_a_rate_limit_is_retried_until_the_service_answers(self, serve: Serve) -> None:
        client, _ = serve(LIMITED, LIMITED, (200, {}, b'{"done": true}'))
        assert client.read() == {"done": True}
        assert client.requests_sent == 3

    def test_a_rate_limit_that_lasts_ends_after_the_retries(self, serve: Serve) -> None:
        client, _ = serve(*[LIMITED] * (SampleClient.RETRIES_MAX + 1))
        with pytest.raises(SEProjectToolRateLimitedError) as raised:
            client.read("list")
        assert raised.value.cause == "Sample still rate-limits the calls after 3 retries."
        assert (raised.value.adapter_id, raised.value.operation) == ("sample", "list")
        assert client.requests_sent == SampleClient.RETRIES_MAX + 1

    @pytest.mark.parametrize(
        ("headers", "wait_s"),
        [
            ({}, 7.0),
            ({"retry-after": "2.5"}, 2.5),
            ({"retry-after": "tomorrow"}, 7.0),
            ({"retry-after": "-4"}, 0.0),
            ({"retry-after": "86400"}, SampleClient.RETRY_WAIT_S_MAX),
        ],
    )
    def test_the_wait_is_the_one_asked_for_within_its_bounds(
        self, store: CredentialStore, headers: Dict[str, str], wait_s: float
    ) -> None:
        client = SampleClient("http://127.0.0.1:9", store, retry_wait_s=7.0)
        assert client._wait_s(429, headers, b"", 0) == wait_s
        assert client._wait_s(500, headers, b"", 0) is None

    def test_a_closed_port_is_unreachable(self, store: CredentialStore) -> None:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            SampleClient(f"http://127.0.0.1:{port}", store).read()
        assert raised.value.cause == "Cannot reach Sample for read: URLError."

    @pytest.mark.parametrize("status", [200, 500])
    def test_an_answer_cut_in_the_middle_is_unreachable(self, serve: Serve, status: int) -> None:
        client, _ = serve((status, {"Content-Length": "100"}, b"half"))
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            client.read()
        assert "IncompleteRead" in raised.value.cause

    def test_an_empty_answer_is_none_and_one_that_is_not_json_is_refused(self, serve: Serve) -> None:
        client, _ = serve((200, {}, b" \n"), (200, {}, b"<html>"))
        assert client.read() is None
        with pytest.raises(SEProjectToolRefusedError) as raised:
            client.read()
        assert raised.value.cause == "The Sample answer is not JSON."

    def test_neither_the_token_nor_the_address_is_logged_or_quoted(
        self, serve: Serve, caplog: pytest.LogCaptureFixture
    ) -> None:
        client, _ = serve(*[LIMITED] * (SampleClient.RETRIES_MAX + 1))
        with caplog.at_level(logging.DEBUG), pytest.raises(SEProjectToolRateLimitedError) as raised:
            client.read()
        shown = caplog.text + str(raised.value)
        assert TOKEN not in shown
        assert "secret-path" not in shown
        assert client.address not in shown
