from __future__ import annotations

# Standard library imports
import asyncio
import logging
import socket
import traceback
from typing import Dict, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.trello.server.server import TrelloStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestTrelloApi:
    def _api_without(self, stand_in: TrelloStandIn, variable: str) -> TrelloApi:
        environment: Dict[str, str] = {
            "HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY,
            "HSCAFFOLD_TRELLO_TOKEN": TrelloStandIn.TOKEN,
        }
        del environment[variable]
        store = CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])
        return TrelloApi(store=store, base_url=stand_in.url, retry_wait_s=0.0)

    def test_a_get_returns_the_parsed_json(self, trello_api: TrelloApi) -> None:
        answer = asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        assert isinstance(answer, dict)
        assert answer.get("id") == "account-a"

    def test_the_authorization_header_is_exact(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        expected = f'OAuth oauth_consumer_key="{TrelloStandIn.KEY}", oauth_token="{TrelloStandIn.TOKEN}"'
        assert trello_stand_in.authorizations == [expected]

    def test_no_key_or_token_is_in_a_query_string(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        asyncio.run(trello_api.request("GET", "/members/me", "whoami", params={"fields": "id"}))
        for _method, path in trello_stand_in.calls:
            assert TrelloStandIn.KEY not in path
            assert TrelloStandIn.TOKEN not in path
            assert "key=" not in path
            assert "token=" not in path

    def test_params_go_in_the_query_string(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        asyncio.run(trello_api.request("GET", "/members/me", "whoami", params={"fields": "id,name"}))
        method, path = trello_stand_in.calls[0]
        assert method == "GET"
        assert path.startswith("/1/members/me?")
        assert "fields=id%2Cname" in path

    def test_a_trailing_slash_of_the_base_url_is_stripped(
        self, trello_store: CredentialStore, trello_stand_in: TrelloStandIn
    ) -> None:
        api = TrelloApi(store=trello_store, base_url=trello_stand_in.url + "/", retry_wait_s=0.0)
        asyncio.run(api.request("GET", "/members/me", "whoami"))
        assert trello_stand_in.calls[0][1] == "/1/members/me"

    def test_the_credentials_are_read_once(self, trello_stand_in: TrelloStandIn) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "trello")] = TrelloStandIn.TOKEN
        keyring.entries[("hscaffold", "trello-key")] = TrelloStandIn.KEY
        api = TrelloApi(
            store=CredentialStore(environment={}, backend=keyring, masks=[]),
            base_url=trello_stand_in.url,
            retry_wait_s=0.0,
        )
        asyncio.run(api.request("GET", "/members/me", "whoami"))
        reads = len(keyring.calls)
        asyncio.run(api.request("GET", "/members/me", "whoami"))
        assert reads == 2
        assert len(keyring.calls) == reads

    def test_a_missing_token_is_unauthorized_and_makes_no_call(self, trello_stand_in: TrelloStandIn) -> None:
        api = self._api_without(trello_stand_in, "HSCAFFOLD_TRELLO_TOKEN")
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(api.request("GET", "/members/me", "whoami"))
        text = str(raised.value)
        assert "trello" in text
        assert "HSCAFFOLD_TRELLO_TOKEN" in text
        assert "hscaffold credentials set trello" in text
        assert TrelloStandIn.KEY not in text
        assert trello_stand_in.calls == []

    def test_a_missing_key_is_unauthorized_and_makes_no_call(self, trello_stand_in: TrelloStandIn) -> None:
        api = self._api_without(trello_stand_in, "HSCAFFOLD_TRELLO_KEY_TOKEN")
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(api.request("GET", "/members/me", "whoami"))
        text = str(raised.value)
        assert "trello-key" in text
        assert "HSCAFFOLD_TRELLO_KEY_TOKEN" in text
        assert "hscaffold credentials set trello-key" in text
        assert TrelloStandIn.TOKEN not in text
        assert trello_stand_in.calls == []

    def test_a_refused_credential_is_unauthorized(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        trello_stand_in.refuse_credentials()
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        text = str(raised.value)
        assert "trello-key" in text
        assert "hscaffold credentials set" in text

    def test_an_unknown_id_is_refused(self, trello_api: TrelloApi) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(trello_api.request("GET", "/boards/unknown", "find board"))

    def test_two_rate_limits_are_retried_then_the_call_succeeds(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        trello_stand_in.rate_limit(2)
        answer = asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        assert isinstance(answer, dict)
        assert len(trello_stand_in.calls) == 3

    def test_three_rate_limits_raise_after_three_calls(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        trello_stand_in.rate_limit(3)
        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        assert len(trello_stand_in.calls) == 3

    def test_another_4xx_raises_the_refusal_class_given(self, trello_api: TrelloApi) -> None:
        with pytest.raises(SEProjectToolTransitionError):
            asyncio.run(
                trello_api.request(
                    "GET",
                    "/members/me",
                    "move card",
                    params={"key": "x"},
                    refusal=SEProjectToolTransitionError,
                )
            )

    def test_another_4xx_is_refused_by_default(self, trello_api: TrelloApi) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(trello_api.request("GET", "/members/me", "whoami", params={"key": "x"}))

    def test_a_closed_server_is_unreachable(self, trello_store: CredentialStore) -> None:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        api = TrelloApi(store=trello_store, base_url=f"http://127.0.0.1:{port}/1", retry_wait_s=0.0)
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            asyncio.run(api.request("GET", "/members/me", "whoami"))
        assert raised.value.operation == "whoami"

    @pytest.mark.parametrize(
        ("setup", "expected"),
        [
            ("refuse", SEProjectToolUnauthorizedError),
            ("unknown", SEProjectToolRefusedError),
            ("limit", SEProjectToolRateLimitedError),
            ("bad", SEProjectToolTransitionError),
        ],
    )
    def test_every_error_carries_the_adapter_id_and_the_operation(
        self,
        trello_api: TrelloApi,
        trello_stand_in: TrelloStandIn,
        setup: str,
        expected: Type[SEProjectToolError],
    ) -> None:
        path = "/members/me"
        params: Optional[Dict[str, str]] = None
        if setup == "refuse":
            trello_stand_in.refuse_credentials()
        elif setup == "unknown":
            path = "/boards/unknown"
        elif setup == "limit":
            trello_stand_in.rate_limit(3)
        else:
            params = {"key": "x"}
        with pytest.raises(expected) as raised:
            asyncio.run(
                trello_api.request("GET", path, "the operation", params=params, refusal=SEProjectToolTransitionError)
            )
        if setup == "unknown":
            assert isinstance(raised.value, SEProjectToolRefusedError)
        assert raised.value.adapter_id == "trello"
        assert raised.value.operation == "the operation"

    def test_permissions_give_read_and_write(self, trello_api: TrelloApi) -> None:
        assert asyncio.run(trello_api.permissions("check permissions")) == ["read", "write"]

    def test_permissions_give_read_only_when_the_token_cannot_write(self, trello_store: CredentialStore) -> None:
        stand_in = TrelloStandIn(write=False)
        stand_in.listen()
        try:
            api = TrelloApi(store=trello_store, base_url=stand_in.url, retry_wait_s=0.0)
            assert asyncio.run(api.permissions("check permissions")) == ["read"]
        finally:
            stand_in.close()

    def test_no_secret_or_address_reaches_a_log_or_an_error(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn, caplog: pytest.LogCaptureFixture
    ) -> None:
        texts = []
        with caplog.at_level(logging.DEBUG, logger="hscaffold"):
            asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
            asyncio.run(trello_api.permissions("check permissions"))
            trello_stand_in.rate_limit(1)
            asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
            for call in (
                lambda: asyncio.run(trello_api.request("GET", "/boards/unknown", "find board")),
                lambda: asyncio.run(trello_api.request("GET", "/members/me", "whoami", params={"key": "x"})),
            ):
                with pytest.raises(SEProjectToolRefusedError) as raised:
                    call()
                texts.append(str(raised.value))
            trello_stand_in.refuse_credentials()
            with pytest.raises(SEProjectToolUnauthorizedError) as unauthorized:
                asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
            texts.append(str(unauthorized.value))
        texts.extend(record.getMessage() for record in caplog.records)
        assert caplog.records
        address = trello_stand_in.url.split("//", 1)[1].split("/", 1)[0]
        for text in texts:
            assert TrelloStandIn.KEY not in text
            assert TrelloStandIn.TOKEN not in text
            assert address not in text

    @pytest.mark.parametrize("method", ["POST", "PUT"])
    def test_a_long_body_goes_in_a_form_body_not_the_address(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn, method: str
    ) -> None:
        text = "é" * 10000
        asyncio.run(
            trello_api.request("POST", "/cards", "create", params={"idList": "list-1", "name": "T1.01", "desc": text})
        )
        card_id = "/cards/card-1"
        if method == "PUT":
            asyncio.run(trello_api.request("PUT", card_id, "update", params={"desc": text + "!"}))
        assert all(len(path) < TrelloStandIn.ADDRESS_CHARS_MAX for _method, path in trello_stand_in.calls)
        assert trello_stand_in.forms[-1]["desc"] == (text if method == "POST" else text + "!")
        assert trello_stand_in.card("card-1")["desc"] == (text if method == "POST" else text + "!")

    def test_a_get_keeps_its_parameters_in_the_query_string(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        asyncio.run(trello_api.request("GET", "/members/me", "whoami", params={"fields": "id"}))
        assert trello_stand_in.bodies == [""]

    @pytest.mark.parametrize(
        ("variable", "name"),
        [("HSCAFFOLD_TRELLO_KEY_TOKEN", "trello-key"), ("HSCAFFOLD_TRELLO_TOKEN", "trello")],
    )
    def test_a_secret_with_a_line_break_is_refused_and_never_quoted(
        self, trello_stand_in: TrelloStandIn, variable: str, name: str
    ) -> None:
        secret = "abc\ndef-secret"
        environment: Dict[str, str] = {
            "HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY,
            "HSCAFFOLD_TRELLO_TOKEN": TrelloStandIn.TOKEN,
            variable: secret,
        }
        store = CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])
        api = TrelloApi(store=store, base_url=trello_stand_in.url, retry_wait_s=0.0)
        for call in (
            lambda: asyncio.run(api.request("GET", "/members/me", "whoami")),
            lambda: asyncio.run(api.permissions("check permissions")),
        ):
            with pytest.raises(SEProjectToolUnauthorizedError) as raised:
                call()
            assert name in str(raised.value)
            assert f"hscaffold credentials set {name}" in str(raised.value)
            assert "def-secret" not in "".join(traceback.format_exception(raised.value))
        assert trello_stand_in.calls == []

    def test_the_token_is_quoted_in_the_path(self, trello_stand_in: TrelloStandIn) -> None:
        environment = {"HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY, "HSCAFFOLD_TRELLO_TOKEN": "a/b c"}
        store = CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])
        api = TrelloApi(store=store, base_url=trello_stand_in.url, retry_wait_s=0.0)
        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(api.permissions("check permissions"))
        assert trello_stand_in.calls[0][1].startswith("/1/tokens/a%2Fb%20c?")

    def test_a_cut_answer_is_unreachable(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        trello_stand_in.cut_answer()
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        assert raised.value.operation == "whoami"

    def test_a_body_that_is_not_json_is_refused(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        trello_stand_in.answer_not_json()
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(trello_api.request("GET", "/members/me", "whoami"))
        assert "not JSON" in str(raised.value)
        assert "A proxy page" not in str(raised.value)
