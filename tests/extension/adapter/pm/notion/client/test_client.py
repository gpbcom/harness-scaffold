from __future__ import annotations

# Standard library imports
import logging
import socket
import threading
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
from keyring.backend import KeyringBackend
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.notion.server.server import NotionStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring

ClientFactory = Callable[[str, Dict[str, str], Optional[KeyringBackend]], NotionClient]


class TestNotionClient:
    def _closed_port_url(self) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        return f"http://127.0.0.1:{port}"

    def _serve_once(self, listener: socket.socket, reply: bytes) -> None:
        connection, _ = listener.accept()
        with connection:
            connection.recv(65536)
            connection.sendall(reply)

    def _fail(self, scenario: str, stand_in: NotionStandIn, client_with: ClientFactory) -> SEProjectToolError:
        good = {"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}
        if scenario == "missing-token":
            client = client_with(stand_in.url, {}, None)
        elif scenario == "failing-keyring":
            client = client_with(stand_in.url, {}, StandInKeyring(failing=True))
        elif scenario == "wrong-token":
            client = client_with(stand_in.url, {"HSCAFFOLD_NOTION_TOKEN": "ntn_wrong"}, None)
        elif scenario == "not-found":
            client = client_with(stand_in.url, good, None)
        elif scenario == "rate-limited":
            stand_in.rate_limited = 10
            client = client_with(stand_in.url, good, None)
        elif scenario == "server-errors":
            stand_in.server_errors = 10
            client = client_with(stand_in.url, good, None)
        else:
            client = client_with(self._closed_port_url(), good, None)
        path = "/v1/pages/unknown" if scenario == "not-found" else "/v1/users/me"
        with pytest.raises(SEProjectToolError) as caught:
            client.get("read the bot user", path)
        return caught.value

    def test_a_truncated_answer_is_unreachable(self, client_with: ClientFactory) -> None:
        reply = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 100\r\n\r\n{}"
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            thread = threading.Thread(target=self._serve_once, args=(listener, reply))
            thread.start()
            client = client_with(f"http://127.0.0.1:{port}", {"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}, None)

            with pytest.raises(SEProjectToolUnreachableError):
                client.get("read the bot user", "/v1/users/me")
            thread.join(timeout=5)

    def test_a_get_sends_the_token_the_version_and_the_content_type(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        answer = client.get("read the bot user", "/v1/users/me")

        assert isinstance(answer, dict)
        assert answer
        headers = {key.lower(): value for key, value in stand_in.headers[-1].items()}
        assert headers["authorization"] == f"Bearer {NotionStandIn.TOKEN}"
        assert headers["notion-version"] == "2022-06-28"
        assert headers["content-type"] == "application/json"
        assert stand_in.calls[-1] == ("GET", "/v1/users/me")

    def test_post_sends_the_json_body(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        answer = client.post("query the database", f"/v1/databases/{NotionStandIn.DATABASE_ID}/query", {})

        assert isinstance(answer, dict)
        assert stand_in.calls[-1] == ("POST", f"/v1/databases/{NotionStandIn.DATABASE_ID}/query")

    def test_patch_sends_the_json_body(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        body: Dict[str, JsonValue] = {"title": [{"text": {"content": "Renamed"}}]}

        client.patch("rename the database", f"/v1/databases/{NotionStandIn.DATABASE_ID}", body)

        assert stand_in.calls[-1] == ("PATCH", f"/v1/databases/{NotionStandIn.DATABASE_ID}")

    def test_a_missing_token_is_unauthorised_and_makes_no_call(
        self, stand_in: NotionStandIn, client_with: ClientFactory
    ) -> None:
        client = client_with(stand_in.url, {}, None)

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            client.get("read the bot user", "/v1/users/me")

        assert caught.value.adapter_id == "notion"
        assert caught.value.operation == "read the bot user"
        assert "notion" in str(caught.value)
        assert "hscaffold credentials set notion" in str(caught.value)
        assert stand_in.calls == []

    def test_a_failing_keyring_is_unauthorised(self, stand_in: NotionStandIn, client_with: ClientFactory) -> None:
        client = client_with(stand_in.url, {}, StandInKeyring(failing=True))

        with pytest.raises(SEProjectToolUnauthorizedError):
            client.get("read the bot user", "/v1/users/me")

        assert stand_in.calls == []

    def test_a_wrong_token_is_unauthorised(self, stand_in: NotionStandIn, client_with: ClientFactory) -> None:
        client = client_with(stand_in.url, {"HSCAFFOLD_NOTION_TOKEN": "ntn_wrong"}, None)

        with pytest.raises(SEProjectToolUnauthorizedError):
            client.get("read the bot user", "/v1/users/me")

    def test_a_404_is_refused_and_quotes_notions_message(self, client: NotionClient) -> None:
        with pytest.raises(SEProjectToolRefusedError) as caught:
            client.get("read a page", "/v1/pages/unknown")

        assert "404" in str(caught.value)
        assert caught.value.adapter_id == "notion"

    def test_a_rate_limit_is_waited_out_and_retried(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        stand_in.rate_limited = 2

        answer = client.get("read the bot user", "/v1/users/me")

        assert isinstance(answer, dict)
        assert len(stand_in.calls) == 3

    def test_a_rate_limit_that_lasts_is_reported_after_the_retries(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        stand_in.rate_limited = 10

        with pytest.raises(SEProjectToolRateLimitedError):
            client.get("read the bot user", "/v1/users/me")

        assert len(stand_in.calls) == 1 + NotionClient.RETRIES_MAX

    def test_server_errors_that_last_are_unreachable_after_the_retries(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        stand_in.server_errors = 10

        with pytest.raises(SEProjectToolUnreachableError):
            client.get("read the bot user", "/v1/users/me")

        assert len(stand_in.calls) == 1 + NotionClient.RETRIES_MAX

    def test_a_closed_port_is_unreachable(self, client_with: ClientFactory) -> None:
        client = client_with(self._closed_port_url(), {"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}, None)

        with pytest.raises(SEProjectToolUnreachableError):
            client.get("read the bot user", "/v1/users/me")

    @pytest.mark.parametrize(
        "scenario",
        [
            "missing-token",
            "failing-keyring",
            "wrong-token",
            "not-found",
            "rate-limited",
            "server-errors",
            "closed-port",
        ],
    )
    def test_the_token_is_never_in_an_error_or_a_log_line(
        self,
        scenario: str,
        stand_in: NotionStandIn,
        client_with: ClientFactory,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)

        error = self._fail(scenario, stand_in, client_with)

        assert NotionStandIn.TOKEN not in str(error)
        messages: List[str] = [record.getMessage() for record in caplog.records]
        assert all(NotionStandIn.TOKEN not in message for message in messages)

    def test_the_token_is_never_in_a_returned_answer(
        self, client: NotionClient, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)

        answer = client.get("read the bot user", "/v1/users/me")

        assert NotionStandIn.TOKEN not in repr(answer)
        assert all(NotionStandIn.TOKEN not in record.getMessage() for record in caplog.records)
