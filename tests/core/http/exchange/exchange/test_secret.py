from __future__ import annotations

import asyncio
import logging
from typing import Optional

import pytest

from hscaffold.core.http.exception import SEHttpUnreachable
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from tests.core.http.exchange.exchange.stand_in_server import StandInServer

ADDRESS_SECRET = "address-s3cret"
HEADER_SECRET = "header-s3cret"
BODY_SECRET = "body-s3cret"
SECRETS = (ADDRESS_SECRET, HEADER_SECRET, BODY_SECRET)


def an_exchange_factory(address: str, timeout_s: float = 30.0) -> HttpExchangeFactory:
    return HttpExchangeFactory(
        "post",
        f"{address}?token={ADDRESS_SECRET}",
        headers={"Authorization": f"Bearer {HEADER_SECRET}"},
        body=f"password={BODY_SECRET}".encode(),
        timeout_s=timeout_s,
    )


class TestSecret:
    @pytest.mark.parametrize("status", [200, 302, 401, 500])
    def test_no_secret_is_logged_when_an_answer_comes(self, status: int, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG), StandInServer() as server:
            server.script("/thing", status=status)
            exchange = an_exchange_factory(f"{server.url}/thing").create()
            asyncio.run(exchange.execute())
        assert exchange.status == status
        assert caplog.records
        for secret in SECRETS:
            assert secret not in caplog.text

    @pytest.mark.parametrize(
        ("delay_s", "length"),
        [(5.0, None), (0.0, 100)],
        ids=["timeout", "cut answer"],
    )
    def test_no_secret_is_logged_or_raised_when_no_answer_comes(
        self, delay_s: float, length: Optional[int], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG), StandInServer() as server:
            server.script("/thing", delay_s=delay_s, length=length)
            exchange = an_exchange_factory(f"{server.url}/thing", timeout_s=0.2).create()
            with pytest.raises(SEHttpUnreachable) as raised:
                asyncio.run(exchange.execute())
        assert caplog.records
        error = raised.value
        for secret in SECRETS:
            assert secret not in caplog.text
            assert secret not in str(error)
            assert secret not in error.cause
            assert secret not in error.action

    def test_no_secret_is_logged_or_raised_for_an_unsupported_scheme(self, caplog: pytest.LogCaptureFixture) -> None:
        exchange = an_exchange_factory("ftp://127.0.0.1/thing").create()
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHttpUnreachable) as raised:
            asyncio.run(exchange.execute())
        for secret in SECRETS:
            assert secret not in caplog.text
            assert secret not in str(raised.value)
