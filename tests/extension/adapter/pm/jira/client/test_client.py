from __future__ import annotations

# Standard library imports
import asyncio
import base64
import logging
import socket
from typing import Callable, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.jira.client.client import JiraClient
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.jira.api.server import RecordedJiraApi


class TestJiraClient:
    def _client(self, api: RecordedJiraApi, token: str = "") -> JiraClient:
        return JiraClient(api.site, RecordedJiraApi.EMAIL, token or RecordedJiraApi.TOKEN)

    def _closed_site(self) -> str:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        return f"http://127.0.0.1:{port}"

    def _text(self, error: SEProjectToolError) -> str:
        return f"{error.message} {error!s} {error.adapter_id} {error.operation}"

    def test_get_myself_returns_the_dict(self, api: RecordedJiraApi) -> None:
        answer = asyncio.run(self._client(api).request("whoami", "GET", "/myself"))
        assert isinstance(answer, dict)
        assert answer["emailAddress"] == RecordedJiraApi.EMAIL
        assert "accountId" in answer

    def test_the_site_trailing_slash_is_dropped(self, api: RecordedJiraApi) -> None:
        client = JiraClient(api.site + "/", RecordedJiraApi.EMAIL, RecordedJiraApi.TOKEN)
        assert client.site == api.site.rstrip("/")

    def test_the_authorization_is_basic_from_the_email_and_the_token(self, api: RecordedJiraApi) -> None:
        client = self._client(api)
        raw = f"{RecordedJiraApi.EMAIL}:{RecordedJiraApi.TOKEN}".encode()
        assert client.basic == "Basic " + base64.b64encode(raw).decode("ascii")
        assert client.adapter_id == "jira"

    def test_a_204_answer_returns_none(self, api: RecordedJiraApi) -> None:
        client = self._client(api)
        body: Dict[str, JsonValue] = {"fields": {"summary": "Assign me", "issuetype": {"id": "10003"}}}
        created = asyncio.run(client.request("create", "POST", "/issue", body=body))
        assert isinstance(created, dict)
        answer = asyncio.run(
            client.request("assign", "PUT", f"/issue/{created['key']}/assignee", body={"accountId": None})
        )
        assert answer is None

    def test_a_wrong_token_is_unauthorized_and_names_the_credential(self, api: RecordedJiraApi) -> None:
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(self._client(api, token="wrong-token").request("whoami", "GET", "/myself"))
        text = self._text(raised.value)
        assert "jira" in text
        assert "401" in text
        assert "hscaffold credentials set jira" in text
        assert "HSCAFFOLD_JIRA_TOKEN" in text

    def test_a_403_names_the_permissions_it_is_given(self, start_api: Callable[..., RecordedJiraApi]) -> None:
        api = start_api(granted=[])
        body: Dict[str, JsonValue] = {"fields": {"summary": "Nope"}}
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(self._client(api).request("create_item", "POST", "/issue", body=body, needs=("CREATE_ISSUES",)))
        text = self._text(raised.value)
        assert "403" in text
        assert "CREATE_ISSUES" in text
        assert RecordedJiraApi.TOKEN not in text

    def test_an_unknown_issue_is_refused_with_jiras_reason(self, api: RecordedJiraApi) -> None:
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(self._client(api).request("read", "GET", f"/issue/{RecordedJiraApi.KEY}-9999"))
        assert "404" in raised.value.message
        assert "Issue does not exist or you do not have permission to see it." in raised.value.message

    def test_a_blank_summary_is_refused_with_the_summary_error(self, api: RecordedJiraApi) -> None:
        body: Dict[str, JsonValue] = {"fields": {"summary": "  ", "project": {"key": RecordedJiraApi.KEY}}}
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(self._client(api).request("create", "POST", "/issue", body=body))
        assert "400" in raised.value.message
        assert "You must specify a summary of the issue." in raised.value.message

    def test_a_rate_limit_is_waited_for_and_retried(self, start_api: Callable[..., RecordedJiraApi]) -> None:
        api = start_api(rate_limited=2)
        answer = asyncio.run(self._client(api).request("whoami", "GET", "/myself"))
        assert isinstance(answer, dict)
        assert len(api.requests) == 3

    def test_a_rate_limit_that_lasts_is_raised_after_the_retries(
        self, start_api: Callable[..., RecordedJiraApi]
    ) -> None:
        api = start_api(rate_limited=JiraClient.RETRIES_MAX + 1)
        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(self._client(api).request("whoami", "GET", "/myself"))
        assert len(api.requests) == JiraClient.RETRIES_MAX + 1

    def test_a_closed_port_is_unreachable_and_names_the_host(self) -> None:
        site = self._closed_site()
        client = JiraClient(site, RecordedJiraApi.EMAIL, RecordedJiraApi.TOKEN)
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            asyncio.run(client.request("whoami", "GET", "/myself"))
        assert "whoami" in raised.value.message
        assert "127.0.0.1" in raised.value.message

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [
            ("unauthorized", SEProjectToolUnauthorizedError),
            ("refused", SEProjectToolRefusedError),
            ("unreachable", SEProjectToolUnreachableError),
        ],
    )
    def test_every_error_carries_the_adapter_id_and_the_operation(
        self, api: RecordedJiraApi, kind: str, expected: Type[SEProjectToolError]
    ) -> None:
        match kind:
            case "unauthorized":
                client, path = self._client(api, token="wrong-token"), "/myself"
            case "refused":
                client, path = self._client(api), f"/issue/{RecordedJiraApi.KEY}-9999"
            case _:
                client = JiraClient(self._closed_site(), RecordedJiraApi.EMAIL, RecordedJiraApi.TOKEN)
                path = "/myself"
        with pytest.raises(expected) as raised:
            asyncio.run(client.request("the-operation", "GET", path))
        assert raised.value.adapter_id == "jira"
        assert raised.value.operation == "the-operation"

    def test_the_adapter_id_given_is_the_one_in_the_error(self, api: RecordedJiraApi) -> None:
        client = JiraClient(api.site, RecordedJiraApi.EMAIL, "wrong-token", adapter_id="jira-two")
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(client.request("whoami", "GET", "/myself"))
        assert raised.value.adapter_id == "jira-two"

    @pytest.mark.parametrize("kind", ["unauthorized", "refused", "unreachable"])
    def test_an_error_is_logged_before_it_is_raised(
        self, api: RecordedJiraApi, caplog: pytest.LogCaptureFixture, kind: str
    ) -> None:
        match kind:
            case "unauthorized":
                client, path = self._client(api, token="wrong-token"), "/myself"
            case "refused":
                client, path = self._client(api), f"/issue/{RecordedJiraApi.KEY}-9999"
            case _:
                client = JiraClient(self._closed_site(), RecordedJiraApi.EMAIL, RecordedJiraApi.TOKEN)
                path = "/myself"
        with caplog.at_level(logging.DEBUG), pytest.raises(SEProjectToolError):
            asyncio.run(client.request("whoami", "GET", path))
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_a_rate_limit_error_is_logged_before_it_is_raised(
        self, start_api: Callable[..., RecordedJiraApi], caplog: pytest.LogCaptureFixture
    ) -> None:
        api = start_api(rate_limited=JiraClient.RETRIES_MAX + 1)
        with caplog.at_level(logging.DEBUG), pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(self._client(api).request("whoami", "GET", "/myself"))
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_neither_the_email_nor_the_token_is_in_an_error_or_a_log(
        self, api: RecordedJiraApi, caplog: pytest.LogCaptureFixture
    ) -> None:
        secrets = [RecordedJiraApi.EMAIL, RecordedJiraApi.TOKEN, self._client(api).basic]
        raw = f"{RecordedJiraApi.EMAIL}:{RecordedJiraApi.TOKEN}"
        secrets.append(base64.b64encode(raw.encode("utf-8")).decode("ascii"))
        texts = []
        with caplog.at_level(logging.DEBUG):
            asyncio.run(self._client(api).request("whoami", "GET", "/myself"))
            for client, path in (
                (JiraClient(api.site, RecordedJiraApi.EMAIL, "wrong-token"), "/myself"),
                (self._client(api), f"/issue/{RecordedJiraApi.KEY}-9999"),
                (JiraClient(self._closed_site(), RecordedJiraApi.EMAIL, RecordedJiraApi.TOKEN), "/myself"),
            ):
                with pytest.raises(SEProjectToolError) as raised:
                    asyncio.run(client.request("whoami", "GET", path))
                texts.append(self._text(raised.value))
        texts.extend(record.getMessage() for record in caplog.records)
        texts.extend(str(record.args) for record in caplog.records)
        for secret in secrets:
            assert not [text for text in texts if secret in text]

    def test_the_query_is_url_encoded(self, api: RecordedJiraApi) -> None:
        asyncio.run(self._client(api).request("whoami", "GET", "/myself", query={"expand": "a b&c"}))
        assert any("expand=a+b%26c" in path for _, path, _ in api.requests)
