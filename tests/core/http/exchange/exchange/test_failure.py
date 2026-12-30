from __future__ import annotations

import asyncio
import logging
import socket
from typing import Type

import httpx
import pytest

from hscaffold.core.http.exception import SEHttpError, SEHttpUnreachable
from hscaffold.core.http.exchange.exchange import HttpExchange
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from tests.core.http.exchange.exchange.stand_in_server import StandInServer


def a_closed_port_address() -> str:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    return f"http://127.0.0.1:{port}/"


def assert_unreachable(exchange: HttpExchange, cause_type: Type[httpx.RequestError]) -> None:
    with pytest.raises(SEHttpUnreachable) as raised:
        asyncio.run(exchange.execute())
    error = raised.value
    assert isinstance(error.__cause__, cause_type)
    assert error.cause == f"The HTTP request got no answer: {type(error.__cause__).__name__}."
    assert error.action == "Check the network and the address, then try again."
    assert exchange.status == 0
    assert exchange.client is None


class TestFailure:
    def test_a_refused_connection_is_unreachable(self) -> None:
        exchange = HttpExchangeFactory("get", a_closed_port_address()).create()
        assert_unreachable(exchange, httpx.ConnectError)

    def test_an_answer_slower_than_the_timeout_is_unreachable(self) -> None:
        with StandInServer() as server:
            server.script("/slow", delay_s=5.0)
            exchange = HttpExchangeFactory("get", f"{server.url}/slow", timeout_s=0.2).create()
            assert_unreachable(exchange, httpx.ReadTimeout)

    def test_a_cut_answer_is_unreachable(self) -> None:
        with StandInServer() as server:
            server.script("/cut", body=b"half", length=100)
            exchange = HttpExchangeFactory("get", f"{server.url}/cut").create()
            assert_unreachable(exchange, httpx.RemoteProtocolError)
        assert len(server.requests) == 1

    def test_an_unsupported_scheme_is_unreachable(self) -> None:
        exchange = HttpExchangeFactory("get", "ftp://127.0.0.1/file").create()
        assert_unreachable(exchange, httpx.UnsupportedProtocol)

    def test_a_failure_is_logged_at_error_with_the_class_of_the_error(self, caplog: pytest.LogCaptureFixture) -> None:
        exchange = HttpExchangeFactory("get", a_closed_port_address()).create()
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHttpUnreachable):
            asyncio.run(exchange.execute())
        errors = [
            record.getMessage()
            for record in caplog.records
            if record.levelno == logging.ERROR and record.name == "hscaffold.core.http.exchange.exchange"
        ]
        assert any("ConnectError" in message for message in errors)

    def test_running_before_initialising_is_refused_and_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        exchange = HttpExchangeFactory("get", a_closed_port_address()).create()
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHttpError) as raised:
            asyncio.run(exchange.run())
        assert type(raised.value) is SEHttpError
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_closing_an_exchange_never_initialised_is_safe(self) -> None:
        exchange = HttpExchangeFactory("get", a_closed_port_address()).create()
        asyncio.run(exchange.close())
        assert exchange.client is None

    def test_closing_twice_is_safe(self) -> None:
        exchange = HttpExchangeFactory("get", a_closed_port_address()).create()

        async def close_twice() -> None:
            await exchange.initialize()
            await exchange.close()
            await exchange.close()

        asyncio.run(close_twice())
        assert exchange.client is None

    def test_closing_after_a_failed_initialise_is_safe(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("NO_PROXY", raising=False)
        monkeypatch.delenv("no_proxy", raising=False)
        monkeypatch.setenv("ALL_PROXY", "bogus://127.0.0.1:1")
        exchange = HttpExchangeFactory("get", a_closed_port_address(), trust_env=True).create()
        with pytest.raises(ValueError, match="Unknown scheme for proxy URL"):
            asyncio.run(exchange.initialize())
        asyncio.run(exchange.close())
        assert exchange.client is None
