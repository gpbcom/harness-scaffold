from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Iterator, Optional, Type

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.shortcut.fake.server import ShortcutStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring

RECORDING = Path(__file__).resolve().parents[5] / "contract" / "pm" / "shortcut" / "recording" / "workspace.json"


class TestShortcutRestClient:
    @pytest.fixture
    def stand_in(self) -> Iterator[ShortcutStandIn]:
        server = ShortcutStandIn(RECORDING)
        server.listen()
        yield server
        server.close()

    @pytest.fixture
    def keyring(self) -> StandInKeyring:
        return StandInKeyring()

    @pytest.fixture
    def store(self, keyring: StandInKeyring) -> CredentialStore:
        return CredentialStore(
            environment={"HSCAFFOLD_SHORTCUT_TOKEN": ShortcutStandIn.TOKEN}, backend=keyring, masks=[]
        )

    @pytest.fixture
    def client(self, stand_in: ShortcutStandIn, store: CredentialStore) -> ShortcutRestClient:
        return ShortcutRestClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0)

    def test_the_defaults_of_the_constructor(self, keyring: StandInKeyring) -> None:
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        client = ShortcutRestClient(store=store)
        assert client.address == "https://api.app.shortcut.com/api/v3"
        assert client.store is store
        assert client.retry_wait_s == 2.0
        assert client.timeout_s == 30.0
        assert ShortcutRestClient.TOKEN_HEADER == "Shortcut-Token"
        assert ShortcutRestClient.ADAPTER_ID == "shortcut"
        assert ShortcutRestClient.RETRIES_MAX == 3
        assert keyring.calls == []

    def test_a_default_store_is_created_when_none_is_given(self) -> None:
        assert isinstance(ShortcutRestClient().store, CredentialStore)

    def test_a_trailing_slash_of_the_endpoint_is_removed(self) -> None:
        assert ShortcutRestClient(endpoint="http://localhost:1/api/v3/").address == "http://localhost:1/api/v3"

    def test_a_get_returns_the_parsed_json(self, client: ShortcutRestClient) -> None:
        answer = asyncio.run(client.request("read-identity", "GET", "/member"))
        assert isinstance(answer, dict)
        assert answer["id"] == "member-viewer"

    def test_a_post_body_arrives_as_json(self, client: ShortcutRestClient, stand_in: ShortcutStandIn) -> None:
        asyncio.run(client.request("create-label", "POST", "/labels", {"name": "ticket-a"}))
        assert stand_in.requests[-1]["method"] == "POST"
        assert stand_in.requests[-1]["path"] == "/labels"
        assert stand_in.requests[-1]["body"] == {"name": "ticket-a"}

    def test_every_request_carries_the_token(self, client: ShortcutRestClient, stand_in: ShortcutStandIn) -> None:
        asyncio.run(client.request("read-identity", "GET", "/member"))
        asyncio.run(client.request("list-teams", "GET", "/groups"))
        assert stand_in.tokens == [ShortcutStandIn.TOKEN, ShortcutStandIn.TOKEN]

    def test_the_token_is_read_once_for_two_requests(self, stand_in: ShortcutStandIn, keyring: StandInKeyring) -> None:
        keyring.entries[(CredentialStore.SERVICE, CredentialName.SHORTCUT.value)] = ShortcutStandIn.TOKEN
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        client = ShortcutRestClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0)
        asyncio.run(client.request("read-identity", "GET", "/member"))
        asyncio.run(client.request("list-teams", "GET", "/groups"))
        assert keyring.calls.count("get_password") == 1

    def test_a_missing_token_is_unauthorized_and_sends_nothing(
        self, stand_in: ShortcutStandIn, keyring: StandInKeyring
    ) -> None:
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        client = ShortcutRestClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0)
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(client.request("read-identity", "GET", "/member"))
        text = str(raised.value)
        assert "shortcut" in text
        assert "HSCAFFOLD_SHORTCUT_TOKEN" in text
        assert "hscaffold credentials set shortcut" in text
        assert stand_in.requests == []

    def test_a_keyring_failure_is_unauthorized_and_sends_nothing(self, stand_in: ShortcutStandIn) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(failing=True), masks=[])
        client = ShortcutRestClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0)
        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(client.request("read-identity", "GET", "/member"))
        assert stand_in.requests == []

    @pytest.mark.parametrize("status", [401, 403])
    def test_a_refused_credential_is_unauthorized_without_retry(
        self, client: ShortcutRestClient, stand_in: ShortcutStandIn, status: int
    ) -> None:
        stand_in.fail_next(status)
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(client.request("read-identity", "GET", "/member"))
        assert "hscaffold credentials set shortcut" in str(raised.value)
        assert len(stand_in.requests) == 1

    def test_two_rate_limits_are_retried_and_the_third_request_succeeds(
        self, client: ShortcutRestClient, stand_in: ShortcutStandIn
    ) -> None:
        stand_in.fail_next(429, count=2)
        answer = asyncio.run(client.request("read-identity", "GET", "/member"))
        assert isinstance(answer, dict)
        assert len(stand_in.requests) == 3

    def test_four_rate_limits_end_in_a_rate_limited_error_after_four_requests(
        self, client: ShortcutRestClient, stand_in: ShortcutStandIn
    ) -> None:
        stand_in.fail_next(429, count=4)
        with pytest.raises(SEProjectToolRateLimitedError) as raised:
            asyncio.run(client.request("read-identity", "GET", "/member"))
        assert "read-identity" in str(raised.value)
        assert len(stand_in.requests) == 4

    def test_a_refusal_quotes_the_message_of_the_answer(
        self, client: ShortcutRestClient, stand_in: ShortcutStandIn
    ) -> None:
        stand_in.fail_next(400)
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(client.request("read-identity", "GET", "/member"))
        assert "Stand-in failure." in str(raised.value)
        assert len(stand_in.requests) == 1

    def test_an_unknown_story_is_refused(self, client: ShortcutRestClient) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(client.request("read-item", "GET", "/stories/987654"))

    def test_a_closed_stand_in_is_unreachable(self, stand_in: ShortcutStandIn, store: CredentialStore) -> None:
        url = stand_in.url
        stand_in.close()
        client = ShortcutRestClient(endpoint=url, store=store, retry_wait_s=0.0, timeout_s=2.0)
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            asyncio.run(client.request("read-identity", "GET", "/member"))
        assert "read-identity" in str(raised.value)

    @pytest.mark.parametrize(
        ("status", "error_type"),
        [
            (400, SEProjectToolRefusedError),
            (401, SEProjectToolUnauthorizedError),
            (429, SEProjectToolRateLimitedError),
        ],
    )
    def test_every_error_carries_the_adapter_id_and_the_operation(
        self,
        client: ShortcutRestClient,
        stand_in: ShortcutStandIn,
        status: int,
        error_type: Type[SEProjectToolError],
    ) -> None:
        stand_in.fail_next(status, count=4)
        with pytest.raises(error_type) as raised:
            asyncio.run(client.request("move-item", "GET", "/member"))
        assert raised.value.adapter_id == "shortcut"
        assert raised.value.operation == "move-item"

    def test_the_token_appears_in_no_log_record_return_value_or_error(
        self, client: ShortcutRestClient, stand_in: ShortcutStandIn, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        returned = asyncio.run(client.request("read-identity", "GET", "/member"))
        stand_in.fail_next(429, count=4)
        error_text: Optional[str] = None
        try:
            asyncio.run(client.request("read-identity", "GET", "/member"))
        except SEProjectToolRateLimitedError as error:
            error_text = str(error)
        assert error_text is not None
        assert ShortcutStandIn.TOKEN not in error_text
        assert ShortcutStandIn.TOKEN not in repr(returned)
        assert ShortcutStandIn.TOKEN not in caplog.text
        assert all(ShortcutStandIn.TOKEN not in record.getMessage() for record in caplog.records)
