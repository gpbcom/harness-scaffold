from __future__ import annotations

import asyncio
import json
import logging
import socket
from datetime import UTC, datetime
from typing import Iterator, Optional

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.engine.orchestrator.notify.exception import SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.sink.webhook.webhook import WebhookSink
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.engine.orchestrator.notify.sink.stand_in_server import StandInServer


class TestWebhookSink:
    URL_KEY = "notify-hook"
    TOKEN = "hook-token-5f2c9a71d4"

    @pytest.fixture
    def server(self) -> Iterator[StandInServer]:
        stand_in = StandInServer()
        yield stand_in
        stand_in.close()

    def _notification(self) -> Notification:
        return Notification(
            id="0123456789abcdef",
            event=NotifyEvent.PLAN_TO_APPROVE,
            project="demo",
            ticket="T9.30",
            summary="The plan of T9.30 awaits you: café.",
            time=datetime(2026, 12, 30, 12, 0, tzinfo=UTC),
        )

    def _sink(self, address: Optional[str], timeout_s: float = 10, failing: bool = False) -> WebhookSink:
        backend = StandInKeyring(failing=failing)
        if address is not None:
            backend.entries[(CredentialStore.SERVICE, self.URL_KEY)] = address
        store = CredentialStore(environment={}, backend=backend, masks=[SecretMask()])
        config = NotifySinkConfig.model_validate(
            {"kind": "webhook", "url-key": self.URL_KEY, "events": ["plan-to-approve"]}
        )
        return WebhookSink(config, store=store, timeout_s=timeout_s)

    def _address(self, base: str) -> str:
        return f"{base}/hook?token={self.TOKEN}"

    def _closed_address(self) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        return f"http://127.0.0.1:{port}"

    def _assert_nothing_holds_the_address(self, address: str, message: str, caplog: pytest.LogCaptureFixture) -> None:
        for text in (message, caplog.text):
            assert address not in text
            assert self.TOKEN not in text

    def test_the_scheme_allowed_is_http_or_https(self) -> None:
        assert WebhookSink.ALLOWED_SCHEMES == ("http", "https")

    def test_the_notification_is_posted_as_json_to_the_address_of_the_keyring(self, server: StandInServer) -> None:
        notification = self._notification()
        asyncio.run(self._sink(self._address(server.start())).deliver(notification))
        assert len(server.posted) == 1
        path, content_type, body = server.posted[0]
        assert path == f"/hook?token={self.TOKEN}"
        assert content_type == "application/json"
        assert json.loads(body.decode("utf-8")) == json.loads(notification.to_json())

    @pytest.mark.parametrize("status", [400, 404, 500, 503])
    def test_a_status_of_400_or_more_is_a_failed_sink(
        self, server: StandInServer, status: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server.status = status
        address = self._address(server.start())
        with pytest.raises(SENotifySinkFailedError) as refusal:
            asyncio.run(self._sink(address).deliver(self._notification()))
        assert len(server.posted) == 1
        self._assert_nothing_holds_the_address(address, str(refusal.value), caplog)

    @pytest.mark.parametrize("status", [301, 302, 307, 308])
    def test_a_redirect_is_not_followed_and_is_a_failed_sink(
        self, server: StandInServer, status: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server.status = status
        address = self._address(server.start())
        with pytest.raises(SENotifySinkFailedError) as refusal:
            asyncio.run(self._sink(address).deliver(self._notification()))
        assert len(server.posted) == 1
        self._assert_nothing_holds_the_address(address, str(refusal.value), caplog)

    def test_an_address_with_no_host_is_a_failed_sink(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        address = f"http:///hook?token={self.TOKEN}"
        with pytest.raises(SENotifySinkFailedError) as refusal:
            asyncio.run(self._sink(address).deliver(self._notification()))
        self._assert_nothing_holds_the_address(address, str(refusal.value), caplog)

    @pytest.mark.parametrize("failing", [False, True], ids=["missing-entry", "failing-keyring"])
    def test_an_address_the_keyring_cannot_give_is_a_failed_sink(self, failing: bool) -> None:
        sink = self._sink(None, failing=failing)
        with pytest.raises(SENotifySinkFailedError):
            asyncio.run(sink.deliver(self._notification()))

    @pytest.mark.parametrize(
        "address",
        [f"ftp://127.0.0.1/hook?token={TOKEN}", f"file:///tmp/hook?token={TOKEN}", f"127.0.0.1/hook?token={TOKEN}"],
    )
    def test_an_address_of_another_scheme_is_a_failed_sink(
        self, address: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SENotifySinkFailedError) as refusal:
            asyncio.run(self._sink(address).deliver(self._notification()))
        self._assert_nothing_holds_the_address(address, str(refusal.value), caplog)

    def test_an_address_where_nothing_listens_is_a_failed_sink(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        address = self._address(self._closed_address())
        with pytest.raises(SENotifySinkFailedError) as refusal:
            asyncio.run(self._sink(address).deliver(self._notification()))
        self._assert_nothing_holds_the_address(address, str(refusal.value), caplog)

    def test_a_server_slower_than_the_timeout_is_a_failed_sink(
        self, server: StandInServer, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server.delay_s = 2.0
        address = self._address(server.start())
        with pytest.raises(SENotifySinkFailedError) as refusal:
            asyncio.run(self._sink(address, timeout_s=0.5).deliver(self._notification()))
        self._assert_nothing_holds_the_address(address, str(refusal.value), caplog)

    def test_a_delivery_at_debug_logs_neither_the_address_nor_its_token(
        self, server: StandInServer, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        address = self._address(server.start())
        asyncio.run(self._sink(address).deliver(self._notification()))
        assert len(server.posted) == 1
        self._assert_nothing_holds_the_address(address, "", caplog)
