from __future__ import annotations

import ast
import asyncio
import inspect
import logging
import socket
import time
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Set, Tuple, Type

import pytest
from pydantic import JsonValue

from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.extension.adapter.http.client import HttpClient
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.jira.client.client import JiraClient
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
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
AdapterClient = Type[HttpClient]
TOKEN = "sample-token-123"
LIMITED: Answer = (429, {"Retry-After": "0"}, b"")
LIMITED_WITH_DELAY: Answer = (429, {"Retry-After": "0.2"}, b"")
CLIENTS: List[AdapterClient] = [
    GitHubClient,
    GitLabApi,
    BitbucketApi,
    GitHubApiClient,
    GitLabIssueClient,
    JiraClient,
    LinearGraphqlClient,
    NotionClient,
    ShortcutRestClient,
    TrelloApi,
]
POLICIES = """call-retry:
  agent.default: {attempts: 1}
  http.default: {attempts: 4, wait-s-max: 60.0, retried: [SEProjectToolRateLimitedError]}
  http.sample: {attempts: 2, wait-s-max: 60.0, retried: [SEProjectToolRateLimitedError]}
"""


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
        assert [asyncio.run(client.read()), asyncio.run(client.read())] == [1, 2]
        assert client.token == TOKEN
        assert server.received == [TOKEN, TOKEN]
        assert client.requests_sent == 2

    def test_a_missing_token_is_unauthorized_before_any_request(self, serve: Serve) -> None:
        client, server = serve()
        client.store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(client.read())
        assert raised.value.cause == "No linear token in HSCAFFOLD_LINEAR_TOKEN nor in the keyring."
        assert raised.value.action == "Run hscaffold credentials set linear, or set HSCAFFOLD_LINEAR_TOKEN."
        assert server.received == []

    def test_a_rate_limit_is_retried_until_the_service_answers(self, serve: Serve) -> None:
        client, _ = serve(LIMITED, LIMITED, (200, {}, b'{"done": true}'))
        assert asyncio.run(client.read()) == {"done": True}
        assert client.requests_sent == 3

    def test_a_rate_limited_answer_is_sent_again_after_the_wait_asked_for_or_the_default_one(
        self, serve: Serve, store: CredentialStore
    ) -> None:
        answers = [(429, {"Retry-After": "0.2"}, b""), (429, {}, b""), (200, {}, b"1")]
        scripted, server = serve(*answers)
        client = SampleClient(scripted.address, store, retry_wait_s=0.4)
        assert asyncio.run(client.read()) == 1
        assert client.requests_sent == len(server.received) == 3
        assert client.sent_s is not None
        first, second, third = client.sent_s
        assert 0.19 <= second - first < 0.9
        assert 0.39 <= third - second < 1.0

    def test_a_send_gives_the_status_the_headers_and_the_body(self, serve: Serve) -> None:
        client, server = serve((201, {"X-Sample": "yes"}, b"made"))
        status, headers, raw = asyncio.run(
            client._send_async("read", "GET", client.address + "/secret-path", {"Authorization": "a"})
        )
        assert (status, headers["x-sample"], raw) == (201, "yes", b"made")
        assert server.received == ["a"]

    def test_the_client_has_no_synchronous_send(self) -> None:
        assert not hasattr(HttpClient, "_send")
        assert inspect.iscoroutinefunction(HttpClient._send_async)

    def test_the_asynchronous_path_waits_without_blocking_the_other_coroutines(self, serve: Serve) -> None:
        client, _ = serve(LIMITED_WITH_DELAY, LIMITED_WITH_DELAY, (200, {}, b'{"done": true}'))

        async def read_and_tick() -> Tuple[JsonValue, int]:
            answered = asyncio.Event()

            async def read() -> JsonValue:
                try:
                    return await client.read()
                finally:
                    answered.set()

            async def tick() -> int:
                ticks_while_waiting = 0
                while not answered.is_set():
                    if client.requests_sent in (1, 2):
                        ticks_while_waiting += 1
                    await asyncio.sleep(0.01)
                return ticks_while_waiting

            answer, ticks = await asyncio.gather(read(), tick())
            return answer, ticks

        started_s = time.monotonic()
        answer, ticks = asyncio.run(read_and_tick())
        assert answer == {"done": True}
        assert client.requests_sent == 3
        assert time.monotonic() - started_s >= 0.35
        assert ticks >= 10

    def test_a_rate_limit_that_lasts_ends_after_the_retries(self, serve: Serve) -> None:
        client, _ = serve(*[LIMITED] * (SampleClient.RETRIES_MAX + 1))
        with pytest.raises(SEProjectToolRateLimitedError) as raised:
            asyncio.run(client.read("list"))
        assert raised.value.cause == "Sample still rate-limits the calls after 3 retries."
        assert (raised.value.adapter_id, raised.value.operation) == ("sample", "list")
        assert client.requests_sent == SampleClient.RETRIES_MAX + 1

    @pytest.mark.parametrize(("retries_max", "sent"), [(None, 2), (0, 1)])
    def test_the_policy_of_the_adapter_decides_the_attempts_unless_the_retries_are_given(
        self, serve: Serve, store: CredentialStore, tmp_path: Path, retries_max: Optional[int], sent: int
    ) -> None:
        server_client, server = serve(*[LIMITED] * sent)
        path = tmp_path / "app.yaml"
        path.write_text(POLICIES, encoding="utf-8")
        client = SampleClient(server_client.address, store, retries_max=retries_max, policies=RetryPolicyFile(path))
        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(client.read())
        assert client.requests_sent == sent
        assert len(server.received) == sent

    def test_the_client_leaves_the_exchange_and_the_retries_to_the_core(self) -> None:
        tree = ast.parse(Path(inspect.getfile(HttpClient)).read_text(encoding="utf-8"))
        nodes = list(ast.walk(tree))
        imported: List[str] = []
        from_httpx: Set[str] = set()
        for node in nodes:
            if isinstance(node, ast.Import):
                imported.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.extend(f"{node.module}.{alias.name}" for alias in node.names)
                if node.module.split(".")[0] == "httpx":
                    from_httpx.update(alias.asname or alias.name for alias in node.names)
        forbidden = {"SEHttpError", "SEHttpUnreachable", "OSError", "HTTPException", "HTTPError", "httpx"}
        caught: Set[str] = set()
        for node in nodes:
            if isinstance(node, ast.ExceptHandler) and node.type is not None:
                for part in ast.walk(node.type):
                    if isinstance(part, ast.Name):
                        caught.add(part.id)
                    elif isinstance(part, ast.Attribute):
                        caught.add(part.attr)
        called = {node.func.id for node in nodes if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
        assert not [node for node in nodes if isinstance(node, (ast.While, ast.For, ast.AsyncFor))]
        assert not [name for name in imported if name.split(".")[0] in ("asyncio", "time", "urllib")]
        assert not [name for name in imported if name == "http.client" or name.startswith("http.client.")]
        assert not [node for node in nodes if isinstance(node, ast.Attribute) and node.attr == "sleep"]
        assert not caught & (forbidden | from_httpx)
        assert "AdapterCallGuard" in called

    @pytest.mark.parametrize("client_class", CLIENTS, ids=lambda kind: kind.__name__)
    def test_each_client_has_its_call_retry_entry(self, client_class: AdapterClient) -> None:
        key = "http." + client_class.ADAPTER_ID
        reader = RetryPolicyFile()
        keys = reader.read().keys()
        assert key in keys
        policy = reader.policy(key)
        assert policy.attempts == client_class.RETRIES_MAX + 1
        assert policy.max_wait_s == client_class.RETRY_WAIT_S_MAX
        assert client_class.RATE_LIMITED.__name__ in policy.retried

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
            asyncio.run(SampleClient(f"http://127.0.0.1:{port}", store).read())
        assert raised.value.cause == "Cannot reach Sample for read: ConnectError."

    @pytest.mark.parametrize("status", [200, 500])
    def test_an_answer_cut_in_the_middle_is_unreachable(self, serve: Serve, status: int) -> None:
        client, _ = serve((status, {"Content-Length": "100"}, b"half"))
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            asyncio.run(client.read())
        assert raised.value.cause == "Cannot reach Sample for read: RemoteProtocolError."

    def test_an_empty_answer_is_none_and_one_that_is_not_json_is_refused(self, serve: Serve) -> None:
        client, _ = serve((200, {}, b" \n"), (200, {}, b"<html>"))
        assert asyncio.run(client.read()) is None
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(client.read())
        assert raised.value.cause == "The Sample answer is not JSON."

    def test_neither_the_token_nor_the_address_is_logged_or_quoted(
        self, serve: Serve, caplog: pytest.LogCaptureFixture
    ) -> None:
        client, _ = serve(*[LIMITED] * (SampleClient.RETRIES_MAX + 1))
        with caplog.at_level(logging.DEBUG), pytest.raises(SEProjectToolRateLimitedError) as raised:
            asyncio.run(client.read())
        shown = caplog.text + str(raised.value)
        assert TOKEN not in shown
        assert "secret-path" not in shown
        assert client.address not in shown
