from __future__ import annotations

from logging import getLogger

import pytest

from hscaffold.core.http.exchange.exchange import HttpExchange
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.http.enums import HttpMethod
from hscaffold.model.core.http.request.exception import SEHttpRequestInvalidMethod


class TestHttpExchangeFactory:
    def test_it_is_a_runnable_factory(self) -> None:
        assert isinstance(HttpExchangeFactory("get", "http://127.0.0.1/"), RunnableFactory)

    def test_create_gives_a_new_exchange_each_time(self) -> None:
        factory = HttpExchangeFactory("get", "http://127.0.0.1/")
        first = factory.create()
        second = factory.create()
        assert isinstance(first, HttpExchange)
        assert first is not second

    def test_a_created_exchange_is_not_initialised(self) -> None:
        assert HttpExchangeFactory("get", "http://127.0.0.1/").create().client is None

    def test_the_exchange_carries_the_request_with_the_given_fields(self) -> None:
        factory = HttpExchangeFactory(
            "POST",
            "http://127.0.0.1/thing",
            headers={"X-Custom": "value"},
            body=b"payload",
            timeout_s=5.0,
            trust_env=True,
        )
        request = factory.create().request
        assert request == factory.request
        assert request.method == HttpMethod("post")
        assert request.address == "http://127.0.0.1/thing"
        assert request.headers == [TextEntry(key="X-Custom", value="value")]
        assert request.body == b"payload"
        assert request.timeout_s == 5.0
        assert request.trust_env is True

    def test_the_fields_left_out_keep_their_defaults(self) -> None:
        request = HttpExchangeFactory("get", "http://127.0.0.1/").request
        assert (request.headers, request.body, request.timeout_s, request.trust_env) == ([], None, 30.0, False)

    def test_a_bad_method_is_refused_by_the_constructor(self) -> None:
        with pytest.raises(SEHttpRequestInvalidMethod):
            HttpExchangeFactory("fetch", "http://127.0.0.1/")

    def test_the_factory_keeps_its_logger_and_passes_none_to_the_exchange(self) -> None:
        logger = getLogger("tests.core.http.factory")
        factory = HttpExchangeFactory("get", "http://127.0.0.1/", logger=logger)
        assert factory.logger is logger
        assert factory.create().logger is getLogger("hscaffold.core.http.exchange.exchange")
