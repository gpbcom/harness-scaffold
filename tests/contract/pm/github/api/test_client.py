from __future__ import annotations

import asyncio
import logging
import socket
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.issue.issue import IssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.viewer.viewer import ViewerAnswer
from hscaffold.model.extension.adapter.pm.github.milestone.enums import MilestoneState
from hscaffold.model.extension.adapter.pm.github.milestone.milestone import MilestoneResource
from tests.contract.pm.github.recording.api import RecordedGitHubApi
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestGitHubApiClient:
    def test_a_graphql_call_sends_the_bearer_token_and_the_document_and_returns_the_answer(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi, token: str
    ) -> None:
        answer = asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert answer.viewer.login == "octocat"
        assert recorded_api.operations == ["Viewer"]
        assert recorded_api.authorizations == [f"bearer {token}"]

    @pytest.mark.parametrize(
        ("scopes", "expected"),
        [("project, repo", ["project", "repo"]), ("repo", ["repo"]), (None, None)],
    )
    def test_the_granted_scopes_are_read_from_the_oauth_scopes_header(
        self, scopes: Optional[str], expected: Optional[List[str]], credential_store: CredentialStore
    ) -> None:
        api = RecordedGitHubApi(scopes=scopes)
        api.start()
        try:
            client = GitHubApiClient(api.graphql_url, api.rest_url, store=credential_store)
            assert client.granted_scopes is None
            asyncio.run(client.graphql("check_access", ViewerAnswer, {}))
            assert client.granted_scopes == expected
        finally:
            api.stop()

    def test_the_constructor_sends_nothing_and_reads_no_token(self, recorded_api: RecordedGitHubApi) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])

        client = GitHubApiClient(recorded_api.graphql_url, recorded_api.rest_url, store=store)

        assert client.requests_sent == 0
        assert recorded_api.operations == []

    def test_requests_sent_counts_the_retries_too(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.fail_next(403, '{"message": "Slow down."}', {"Retry-After": "0", "X-RateLimit-Remaining": "0"})

        asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert github_client.requests_sent == 2

    def test_a_token_is_read_from_the_keyring_when_the_environment_has_none(
        self, recorded_api: RecordedGitHubApi, token: str
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "github")] = token
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        client = GitHubApiClient(recorded_api.graphql_url, recorded_api.rest_url, store=store)

        asyncio.run(client.graphql("check_access", ViewerAnswer, {}))

        assert recorded_api.authorizations == [f"bearer {token}"]

    def test_a_missing_token_names_the_credential_and_sends_no_request(self, recorded_api: RecordedGitHubApi) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        client = GitHubApiClient(recorded_api.graphql_url, recorded_api.rest_url, store=store)

        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(client.graphql("check_access", ViewerAnswer, {}))

        assert raised.value.adapter_id == "github-projects"
        assert raised.value.operation == "check_access"
        for text in ("github", "HSCAFFOLD_GITHUB_TOKEN", "hscaffold credentials set github"):
            assert text in str(raised.value)
        assert recorded_api.operations == []
        assert client.requests_sent == 0

    def test_an_unauthorized_answer_is_an_unauthorized_error(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.fail_next(401, '{"message": "Bad credentials"}')

        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

    @pytest.mark.parametrize("status", [403, 429])
    def test_a_rate_limited_answer_is_retried_and_then_succeeds(
        self, status: int, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.fail_next(
            status, '{"message": "Rate limited."}', {"Retry-After": "0", "X-RateLimit-Remaining": "0"}
        )

        answer = asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert answer.viewer.login == "octocat"
        assert recorded_api.operations == ["Viewer"]

    @pytest.mark.parametrize("status", [403, 429])
    def test_a_rate_limit_that_lasts_gives_a_rate_limited_error(
        self, status: int, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        for _ in range(GitHubApiClient.RETRIES_MAX + 1):
            recorded_api.fail_next(
                status, '{"message": "Rate limited."}', {"Retry-After": "0", "X-RateLimit-Remaining": "0"}
            )

        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert github_client.requests_sent == GitHubApiClient.RETRIES_MAX + 1

    def test_a_server_error_is_an_unreachable_error(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.fail_next(502, "Bad gateway")

        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

    def test_a_closed_port_is_an_unreachable_error(self, credential_store: CredentialStore) -> None:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        client = GitHubApiClient(
            f"http://127.0.0.1:{port}/api/graphql", f"http://127.0.0.1:{port}/api/v3", store=credential_store
        )

        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(client.graphql("check_access", ViewerAnswer, {}))

    def test_a_not_found_graphql_error_is_a_refused_error(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.refuse("Issue", "NOT_FOUND", "Could not resolve to a node.")

        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(github_client.graphql("read_item", IssueAnswer, {"id": "missing"}))

    def test_an_insufficient_scopes_graphql_error_is_an_unauthorized_error_naming_the_scope(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.refuse(
            "Viewer", "INSUFFICIENT_SCOPES", "Your token has not been granted the required scopes: ['read:project']."
        )

        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert "github" in str(raised.value)
        assert "read:project" in str(raised.value)

    def test_another_graphql_error_is_a_refused_error_quoting_the_message(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.refuse("Viewer", "UNPROCESSABLE", "The viewer is a teapot.")

        with pytest.raises(SEProjectToolRefusedError, match=r"The viewer is a teapot\."):
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

    def test_another_client_error_is_a_refused_error_quoting_the_message(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.fail_next(422, '{"message": "Validation Failed"}')

        with pytest.raises(SEProjectToolRefusedError, match="Validation Failed"):
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

    def test_the_document_sent_is_the_answer_models(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert recorded_api.operations == [ViewerAnswer.DOCUMENT]

    def test_an_answer_with_an_unknown_key_is_a_refused_error_naming_the_document(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        recorded_api.fail_next(200, '{"data": {"viewer": {"id": "v", "login": "octocat", "name": "N", "email": "x"}}}')

        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert "Viewer" in str(raised.value)
        assert isinstance(raised.value.__cause__, ValidationError)
        assert raised.value.operation == "check_access"

    def test_an_answer_with_a_bad_value_is_a_refused_error(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        recorded_api.fail_next(200, '{"data": {"viewer": {"id": "", "login": "octocat", "name": null}}}')

        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(github_client.graphql("check_access", ViewerAnswer, {}))

        assert isinstance(raised.value.__cause__, SEInvalidModelException)
        assert "octocat" not in str(raised.value)
        assert all("octocat" not in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize("method", ["GET", "POST", "PATCH"])
    def test_rest_sends_the_method_to_the_rest_url_and_returns_the_milestone(
        self, method: str, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        path = "/repos/octo-org/roadmap/milestones"
        if method == "GET":
            recorded_api.seed_milestones(["M1"])
            milestones = asyncio.run(github_client.rest_list("ensure_milestone", path, MilestoneResource))
        elif method == "POST":
            milestones = [
                asyncio.run(github_client.rest("ensure_milestone", method, path, MilestoneResource, {"title": "M1"}))
            ]
        else:
            asyncio.run(github_client.rest("ensure_milestone", "POST", path, MilestoneResource, {"title": "M1"}))
            path = f"{path}/1"
            body: Dict[str, JsonValue] = {"state": "closed"}
            milestones = [asyncio.run(github_client.rest("ensure_milestone", method, path, MilestoneResource, body))]

        assert recorded_api.operations[-1] == f"{method} {path}"
        assert len(milestones) == 1
        assert isinstance(milestones[0], MilestoneResource)
        assert milestones[0].title == "M1"
        assert (milestones[0].state == MilestoneState.CLOSED) == (method == "PATCH")

    def test_a_rest_answer_that_is_no_object_is_refused(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        path = "/repos/octo-org/roadmap/milestones"
        recorded_api.fail_next(200, "[1]")

        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(github_client.rest("ensure_milestone", "POST", path, MilestoneResource, {"title": "M1"}))

        assert GitHubApiClient.NOT_OBJECT_CAUSE.format(method="POST", path=path) in str(raised.value)

    def test_a_rest_list_that_is_no_list_is_refused(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        path = "/repos/octo-org/roadmap/milestones"
        recorded_api.fail_next(200, '{"message": "x"}')

        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(github_client.rest_list("ensure_milestone", path, MilestoneResource))

        assert GitHubApiClient.NOT_LIST_CAUSE.format(path=path) in str(raised.value)

    def test_a_rest_list_entry_the_model_refuses_is_refused(
        self, github_client: GitHubApiClient, recorded_api: RecordedGitHubApi
    ) -> None:
        path = "/repos/octo-org/roadmap/milestones"
        recorded_api.fail_next(200, '[{"number": 0, "title": "M", "state": "open", "node_id": "m"}]')

        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(github_client.rest_list("ensure_milestone", path, MilestoneResource))

        assert GitHubApiClient.BAD_ANSWER_CAUSE.split("{")[0] in str(raised.value)
        assert f"GET {path}" in str(raised.value)
        assert isinstance(raised.value.__cause__, (ValidationError, SEInvalidModelException))

    @pytest.mark.parametrize(
        "scenario",
        ["success", "missing", "unauthorized", "rate-limited", "unreachable", "refused", "scopes"],
    )
    def test_the_token_never_appears_in_an_error_or_a_log_record(
        self,
        scenario: str,
        recorded_api: RecordedGitHubApi,
        github_client: GitHubApiClient,
        token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        client = github_client
        match scenario:
            case "missing":
                store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
                client = GitHubApiClient(recorded_api.graphql_url, recorded_api.rest_url, store=store)
            case "unauthorized":
                recorded_api.fail_next(401, '{"message": "Bad credentials"}')
            case "rate-limited":
                for _ in range(GitHubApiClient.RETRIES_MAX + 1):
                    recorded_api.fail_next(429, '{"message": "Slow."}', {"Retry-After": "0"})
            case "unreachable":
                recorded_api.fail_next(502, "Bad gateway")
            case "refused":
                recorded_api.fail_next(422, '{"message": "Validation Failed"}')
            case "scopes":
                recorded_api.refuse("Viewer", "INSUFFICIENT_SCOPES", "Needs ['read:project'].")

        message = ""
        try:
            asyncio.run(client.graphql("check_access", ViewerAnswer, {}))
        except (
            SEProjectToolUnauthorizedError,
            SEProjectToolRateLimitedError,
            SEProjectToolUnreachableError,
            SEProjectToolRefusedError,
        ) as error:
            message = str(error)

        assert (scenario == "success") == (message == "")
        assert token not in message
        assert all(token not in record.getMessage() for record in caplog.records)
