from __future__ import annotations

import asyncio
from typing import Dict, Optional

import pytest

from hscaffold.core.http.exchange.exchange import HttpExchange
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from tests.core.http.exchange.exchange.stand_in_server import StandInServer


def an_answered_exchange(
    method: str,
    address: str,
    headers: Optional[Dict[str, str]] = None,
    body: Optional[bytes] = None,
) -> HttpExchange:
    exchange = HttpExchangeFactory(method, address, headers=headers, body=body).create()
    asyncio.run(exchange.execute())
    return exchange


class TestAnswer:
    def test_an_exchange_holds_no_answer_before_it_is_executed(self) -> None:
        exchange = HttpExchangeFactory("get", "http://127.0.0.1:1/").create()
        assert (exchange.status, exchange.headers, exchange.body) == (0, {}, b"")

    def test_the_status_headers_and_body_of_the_answer_are_read(self) -> None:
        with StandInServer() as server:
            server.script("/thing", status=201, headers=[("X-Made-Here", "Yes")], body=b"made")
            exchange = an_answered_exchange("get", f"{server.url}/thing")
        assert exchange.status == 201
        assert exchange.headers["x-made-here"] == "Yes"
        assert all(name == name.lower() for name in exchange.headers)
        assert exchange.body == b"made"

    def test_a_repeated_header_is_joined_by_a_comma(self) -> None:
        with StandInServer() as server:
            server.script("/thing", headers=[("X-Link", "one"), ("X-Link", "two")])
            exchange = an_answered_exchange("get", f"{server.url}/thing")
        assert exchange.headers["x-link"] == "one, two"

    @pytest.mark.parametrize("status", [404, 429, 500, 503])
    def test_an_error_status_is_an_answer_and_not_an_error(self, status: int) -> None:
        with StandInServer() as server:
            server.script("/thing", status=status, body=b"no")
            exchange = an_answered_exchange("get", f"{server.url}/thing")
        assert (exchange.status, exchange.body) == (status, b"no")
        assert len(server.requests) == 1

    def test_a_redirect_is_not_followed(self) -> None:
        with StandInServer() as server:
            server.script("/old", status=302, headers=[("Location", f"{server.url}/new")])
            server.script("/new", body=b"followed")
            exchange = an_answered_exchange("get", f"{server.url}/old")
        assert exchange.status == 302
        assert exchange.headers["location"].endswith("/new")
        assert [path for _, path, _, _ in server.requests] == ["/old"]

    @pytest.mark.parametrize("method", ["get", "POST", "Put", "patch", "delete", "head"])
    def test_the_method_is_sent_in_upper_case_exactly_once(self, method: str) -> None:
        with StandInServer() as server:
            server.script("/thing")
            an_answered_exchange(method, f"{server.url}/thing")
        assert [sent for sent, _, _, _ in server.requests] == [method.upper()]

    def test_the_query_the_headers_and_the_body_arrive(self) -> None:
        with StandInServer() as server:
            server.script("/thing")
            an_answered_exchange("post", f"{server.url}/thing?page=2", headers={"X-Custom": "value"}, body=b"payload")
        ((_, path, headers, body),) = server.requests
        assert path == "/thing?page=2"
        assert headers["x-custom"] == "value"
        assert headers["content-length"] == "7"
        assert body == b"payload"

    def test_a_user_and_password_in_the_address_are_not_sent_as_a_credential(self) -> None:
        with StandInServer() as server:
            server.script("/thing")
            address = server.url.replace("http://", "http://someone:hunter2@") + "/thing"
            exchange = an_answered_exchange("get", address)
        ((_, path, headers, _),) = server.requests
        assert exchange.status == 200
        assert path == "/thing"
        assert "authorization" not in headers

    def test_an_executed_exchange_has_closed_its_client(self) -> None:
        with StandInServer() as server:
            server.script("/thing")
            exchange = an_answered_exchange("get", f"{server.url}/thing")
        assert exchange.client is None
