from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Callable, Dict, List, Type

# Third-party imports
import keyring.backends.fail
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketFailure:
    RECORDINGS = Path(__file__).resolve().parent.parent / "recording"

    @pytest.mark.parametrize(
        ("recording", "operation", "error_class", "requests"),
        [
            ("unauthorized", "find_pull_request", SEGitHostUnauthorizedError, 1),
            ("not-found", "get_pull_request", SEGitHostNotFoundError, 1),
            ("refused", "open_pull_request", SEGitHostRefusedError, 2),
            ("rate-limited", "find_pull_request", SEGitHostRateLimitedError, 3),
            ("server-error", "find_pull_request", SEGitHostUnreachableError, 1),
        ],
    )
    def test_each_failure_of_the_host_is_its_own_error_naming_the_adapter_and_the_operation(
        self,
        serve: Callable[[str], RecordedBitbucketServer],
        git_config: GitConfig,
        caplog: pytest.LogCaptureFixture,
        recording: str,
        operation: str,
        error_class: Type[SEGitHostError],
        requests: int,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server = serve(f"failure/{recording}")
        host = RecordedBitbucketHost(git_config)
        with pytest.raises(error_class) as failure:
            self._call(host, operation)
        error = failure.value
        assert error.adapter_id == "bitbucket"
        assert error.operation == operation
        assert len(server.received) == requests
        assert any(record.levelno == logging.ERROR for record in caplog.records)
        self._assert_no_token(str(error), error.cause, error.action, caplog.text)

    def test_a_refusal_quotes_the_message_of_the_host(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("failure/refused")
        host = RecordedBitbucketHost(git_config)
        with pytest.raises(SEGitHostRefusedError) as failure:
            self._call(host, "open_pull_request")
        assert "There are no changes to be pulled" in failure.value.cause

    def test_a_rate_limit_that_lifts_before_the_last_try_succeeds(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("failure/rate-limit-recovered")
        host = RecordedBitbucketHost(git_config)
        assert asyncio.run(host.find_pull_request("feature")) is None
        assert len(server.received) == 2

    def test_a_next_page_on_another_host_is_refused_and_never_requested(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server = serve("failure/off-site-next")
        host = RecordedBitbucketHost(git_config)
        with pytest.raises(SEGitHostRefusedError) as failure:
            asyncio.run(host.find_pull_request("feature"))
        assert "not under the Bitbucket address" in failure.value.cause
        assert len(server.received) == 1
        self._assert_no_token(str(failure.value), caplog.text)

    def test_a_closed_port_is_unreachable(self, git_config: GitConfig, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        server = RecordedBitbucketServer(self.RECORDINGS / "failure" / "server-error.yaml")
        server.listen()
        url = server.url
        server.close()
        store = CredentialStore(environment={"HSCAFFOLD_BITBUCKET_TOKEN": RecordedBitbucketHost.TOKEN})
        host = BitbucketAdapter(git_config, api=BitbucketApi(repository="acme/demo", site=url, store=store))
        with pytest.raises(SEGitHostUnreachableError) as failure:
            asyncio.run(host.find_pull_request("feature"))
        assert failure.value.adapter_id == "bitbucket"
        assert failure.value.operation == "find_pull_request"
        assert any(record.levelno == logging.ERROR for record in caplog.records)
        self._assert_no_token(str(failure.value), caplog.text)

    def test_a_missing_credential_is_unauthorized_and_names_the_command_and_the_variable(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server = serve("failure/rate-limit-recovered")
        store = CredentialStore(environment={}, backend=keyring.backends.fail.Keyring())
        api = BitbucketApi(repository="acme/demo", site=server.url, store=store)
        host = BitbucketAdapter(git_config, api=api)
        with pytest.raises(SEGitHostUnauthorizedError) as failure:
            asyncio.run(host.find_pull_request("feature"))
        error = failure.value
        assert error.adapter_id == "bitbucket"
        assert error.operation == "find_pull_request"
        assert "hscaffold credentials set bitbucket" in error.action
        assert "HSCAFFOLD_BITBUCKET_TOKEN" in error.action
        assert server.received == []
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize("repository", [None, "acme", "acme/", "/demo"])
    def test_a_repository_that_is_not_workspace_and_slug_is_not_found(self, repository: str) -> None:
        store = CredentialStore(environment={"HSCAFFOLD_BITBUCKET_TOKEN": RecordedBitbucketHost.TOKEN})
        api = BitbucketApi(repository=repository, site="http://127.0.0.1:9", store=store)
        with pytest.raises(SEGitHostNotFoundError) as failure:
            api.repository_path("find_pull_request", "pullrequests")
        assert failure.value.adapter_id == "bitbucket"
        assert failure.value.operation == "find_pull_request"

    def test_the_token_is_sent_as_a_bearer_header_and_leaks_nowhere(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        server = serve("failure/rate-limit-recovered")
        host = RecordedBitbucketHost(git_config)
        answer = asyncio.run(host.find_pull_request("feature"))
        texts: List[str] = [repr(answer), caplog.text]
        assert server.received
        for request in server.received:
            headers = self._headers(request["headers"])
            assert headers["authorization"] == f"Bearer {RecordedBitbucketHost.TOKEN}"
        self._assert_no_token(*texts)

    ############################
    # Internal Helpers Methods #
    ############################

    def _call(self, host: RecordedBitbucketHost, operation: str) -> None:
        match operation:
            case "find_pull_request":
                asyncio.run(host.find_pull_request("feature"))
            case "get_pull_request":
                asyncio.run(host.get_pull_request(99))
            case _:
                asyncio.run(host.open_pull_request("feature", "main", "title", "body"))

    def _headers(self, headers: JsonValue) -> Dict[str, str]:
        assert isinstance(headers, dict)
        return {str(name).lower(): str(value) for name, value in headers.items()}

    def _assert_no_token(self, *texts: str) -> None:
        for text in texts:
            assert RecordedBitbucketHost.TOKEN not in text
