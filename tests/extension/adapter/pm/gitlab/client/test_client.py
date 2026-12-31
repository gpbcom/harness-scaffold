from __future__ import annotations

import asyncio
import logging
from typing import Dict, List, Optional, Type, cast

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.label.exception import SEGitLabLabelInvalidName
from hscaffold.model.extension.adapter.pm.gitlab.label.label import GitLabLabel
from hscaffold.model.extension.adapter.pm.gitlab.project.exception import SEInvalidGitLabProjectException
from hscaffold.model.extension.adapter.pm.gitlab.project.project import GitLabProject
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
from tests.contract.pm.gitlab.fake.server import GitLabStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring

ISSUES_PATH = "/projects/acme/tools/demo/issues"


class TestGitLabIssueClient:
    @pytest.fixture
    def client(self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore) -> GitLabIssueClient:
        return GitLabIssueClient(
            site=gitlab_stand_in.url, project=GitLabStandIn.PROJECT, store=gitlab_store, retry_wait_s=0.0
        )

    def test_the_constructor_makes_no_call_and_reads_no_credential(self) -> None:
        keyring = StandInKeyring()
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        client = GitLabIssueClient(store=store)
        assert client.address == "https://gitlab.com"
        assert client.api_address == "https://gitlab.com/api/v4"
        assert client.store is store
        assert client.project is None
        assert client.project_details is None
        assert client.retry_wait_s == 2.0
        assert client.timeout_s == 30.0
        assert GitLabIssueClient.TOKEN_HEADER == "PRIVATE-TOKEN"
        assert GitLabIssueClient.ADAPTER_ID == "gitlab"
        assert GitLabIssueClient.PAGE_SIZE_ITEMS == 100
        assert keyring.calls == []

    def test_a_trailing_slash_of_the_site_is_removed(self) -> None:
        assert GitLabIssueClient(site="http://localhost:1/").address == "http://localhost:1"

    def test_a_site_with_a_path_keeps_it(self) -> None:
        client = GitLabIssueClient(site="http://localhost:1/gitlab/")
        assert client.address == "http://localhost:1/gitlab"
        assert client.api_address == "http://localhost:1/gitlab/api/v4"

    def test_the_project_is_percent_encoded_in_the_path(self, client: GitLabIssueClient) -> None:
        assert client.project_path("read-project") == "/projects/acme%2Ftools%2Fdemo"
        assert client.project_path("read-issues", "/issues") == "/projects/acme%2Ftools%2Fdemo/issues"

    def test_the_call_goes_to_the_instance_and_the_project(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn
    ) -> None:
        asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert gitlab_stand_in.requests[-1]["method"] == "GET"
        assert gitlab_stand_in.requests[-1]["path"] == "/projects/acme/tools/demo"

    def test_a_missing_project_is_refused_and_names_the_setting(self, gitlab_store: CredentialStore) -> None:
        client = GitLabIssueClient(store=gitlab_store)
        with pytest.raises(SEProjectToolRefusedError) as raised:
            client.project_path("read-project")
        assert "project-management.project" in str(raised.value)

    def test_an_issue_path_is_below_the_project(self, client: GitLabIssueClient) -> None:
        assert client.issue_path("read-item", "12") == "/projects/acme%2Ftools%2Fdemo/issues/12"
        assert client.issue_path("read-item", "12", "/notes") == "/projects/acme%2Ftools%2Fdemo/issues/12/notes"

    @pytest.mark.parametrize("tool_id", ["abc", "1/2", "", "1.5", "-3", "12 "])
    def test_an_issue_id_that_is_not_a_decimal_number_is_refused_and_sends_nothing(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn, tool_id: str
    ) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            client.issue_path("read-item", tool_id)
        assert gitlab_stand_in.requests == []

    def test_a_get_returns_the_answer_as_its_model(self, client: GitLabIssueClient) -> None:
        user = asyncio.run(client.request("check-access", "GET", "/user", GitLabUser))
        assert user == GitLabUser(id=1, username="harness-bot", name="Harness Bot", state="active")

    def test_a_sent_request_does_not_read_its_answer(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.workspace.user = cast(Dict[str, JsonValue], [])
        asyncio.run(client.send("check-access", "GET", "/user"))
        assert gitlab_stand_in.requests[-1]["path"] == "/user"

    @pytest.mark.parametrize(
        ("answer", "cause", "raised_by"),
        [
            ([], "not an object", None),
            ({"id": 1}, "unexpected shape", ValidationError),
            ({"id": 1, "name": ""}, "unexpected shape", SEGitLabLabelInvalidName),
        ],
    )
    def test_an_answer_of_an_unexpected_shape_is_refused(
        self,
        client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
        caplog: pytest.LogCaptureFixture,
        answer: JsonValue,
        cause: str,
        raised_by: Optional[Type[Exception]],
    ) -> None:
        gitlab_stand_in.workspace.user = cast(Dict[str, JsonValue], answer)
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(client.request("check-access", "GET", "/user", GitLabLabel))
        assert cause in str(raised.value)
        assert (raised_by is None and raised.value.__cause__ is None) or type(raised.value.__cause__) is raised_by
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_a_post_body_arrives_as_json(self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn) -> None:
        asyncio.run(
            client.send("create-item", "POST", client.project_path("create-item", "/issues"), body={"title": "A"})
        )
        assert gitlab_stand_in.bodies("POST", ISSUES_PATH)[-1]["title"] == "A"

    def test_the_details_read_the_project_once_for_two_calls(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn
    ) -> None:
        assert client.project_details is None
        first = asyncio.run(client.details("read-project"))
        second = asyncio.run(client.details("read-project"))
        assert isinstance(first, GitLabProject)
        assert first == second
        assert client.project_details == first
        assert gitlab_stand_in.count("GET", "/projects/acme/tools/demo") == 1

    def test_the_details_are_the_project_and_its_namespace(self, client: GitLabIssueClient) -> None:
        assert asyncio.run(client.details("read-project")) == GitLabProject(
            id=42,
            path_with_namespace="acme/tools/demo",
            web_url="https://gitlab.example.com/acme/tools/demo",
            namespace_kind="group",
            namespace_path="acme/tools",
        )

    def test_the_details_of_a_project_without_a_namespace_have_none(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn
    ) -> None:
        del gitlab_stand_in.workspace.project["namespace"]
        details = asyncio.run(client.details("read-project"))
        assert details.namespace_kind is None
        assert details.namespace_path is None

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("id", 0),
            ("id", True),
            ("web_url", ""),
            ("web_url", None),
            ("namespace", {"kind": 5, "full_path": "acme/tools"}),
            ("namespace", {"kind": "group", "full_path": ""}),
        ],
    )
    def test_a_malformed_project_answer_is_refused_and_not_cached(
        self,
        client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
        caplog: pytest.LogCaptureFixture,
        key: str,
        value: JsonValue,
    ) -> None:
        gitlab_stand_in.workspace.project[key] = value
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(client.details("read-project"))
        assert isinstance(raised.value.__cause__, SEInvalidGitLabProjectException)
        assert raised.value.operation == "read-project"
        assert client.project_details is None
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_get_all_reads_every_page(self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn) -> None:
        for number in range(120):
            asyncio.run(
                client.send(
                    "create-item",
                    "POST",
                    client.project_path("create-item", "/issues"),
                    body={"title": f"Item {number}"},
                )
            )
        before = gitlab_stand_in.count("GET", ISSUES_PATH)
        items = asyncio.run(client.get_all("list-items", client.project_path("list-items", "/issues"), GitLabIssue))
        assert len(items) >= 120
        assert all(isinstance(item, GitLabIssue) for item in items)
        assert gitlab_stand_in.count("GET", ISSUES_PATH) - before >= 2

    def test_get_all_skips_an_entry_of_an_unexpected_shape_without_logging_its_value(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn, caplog: pytest.LogCaptureFixture
    ) -> None:
        entries: List[JsonValue] = [
            {"id": 1, "name": "kept", "color": "#000000"},
            {"id": "secret-value", "name": "refused"},
            {"name": "secret-value"},
            "secret-value",
        ]
        gitlab_stand_in.workspace.labels[:] = cast(List[Dict[str, JsonValue]], entries)
        found = asyncio.run(client.get_all("read-labels", client.project_path("read-labels", "/labels"), GitLabLabel))
        assert found == [GitLabLabel(id=1, name="kept")]
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 3
        assert all("read-labels" in message for message in warnings)
        assert "secret-value" not in caplog.text

    def test_get_all_refuses_a_page_that_is_not_a_list(self, client: GitLabIssueClient) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(client.get_all("check-access", "/user", GitLabUser))

    def test_every_request_carries_the_token(self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn) -> None:
        asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert gitlab_stand_in.tokens == [GitLabStandIn.TOKEN, GitLabStandIn.TOKEN]

    def test_the_token_is_read_once_for_two_requests(self, gitlab_stand_in: GitLabStandIn) -> None:
        keyring = StandInKeyring()
        keyring.entries[(CredentialStore.SERVICE, CredentialName.GITLAB.value)] = GitLabStandIn.TOKEN
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        client = GitLabIssueClient(
            site=gitlab_stand_in.url, project=GitLabStandIn.PROJECT, store=store, retry_wait_s=0.0
        )
        asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert keyring.calls.count("get_password") == 1

    def test_a_missing_token_is_unauthorized_and_sends_nothing(self, gitlab_stand_in: GitLabStandIn) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        client = GitLabIssueClient(
            site=gitlab_stand_in.url, project=GitLabStandIn.PROJECT, store=store, retry_wait_s=0.0
        )
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        text = str(raised.value)
        assert "HSCAFFOLD_GITLAB_TOKEN" in text
        assert "hscaffold credentials set gitlab" in text
        assert gitlab_stand_in.requests == []

    @pytest.mark.parametrize("status", [401, 403])
    def test_a_refused_credential_is_unauthorized_without_retry(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn, status: int
    ) -> None:
        gitlab_stand_in.fail_next(status)
        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert len(gitlab_stand_in.requests) == 1

    @pytest.mark.parametrize("status", [404, 400, 409])
    def test_a_refusal_quotes_the_message_of_the_answer(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn, status: int
    ) -> None:
        gitlab_stand_in.fail_next(status)
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert "Stand-in failure." in str(raised.value)
        assert len(gitlab_stand_in.requests) == 1

    def test_a_server_failure_is_unreachable(self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn) -> None:
        gitlab_stand_in.fail_next(500)
        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))

    def test_two_rate_limits_are_retried_and_the_third_request_succeeds(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.fail_next(429, count=2)
        asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert len(gitlab_stand_in.requests) == 3

    def test_four_rate_limits_end_in_a_rate_limited_error_after_four_requests(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.fail_next(429, count=4)
        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        assert len(gitlab_stand_in.requests) == 4

    def test_a_closed_stand_in_is_unreachable(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        url = gitlab_stand_in.url
        gitlab_stand_in.close()
        client = GitLabIssueClient(
            site=url, project=GitLabStandIn.PROJECT, store=gitlab_store, retry_wait_s=0.0, timeout_s=2.0
        )
        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))

    @pytest.mark.parametrize(
        ("status", "error_type"),
        [
            (400, SEProjectToolRefusedError),
            (401, SEProjectToolUnauthorizedError),
            (429, SEProjectToolRateLimitedError),
            (500, SEProjectToolUnreachableError),
        ],
    )
    def test_every_error_carries_the_adapter_id_and_the_operation(
        self,
        client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
        status: int,
        error_type: Type[SEProjectToolError],
    ) -> None:
        gitlab_stand_in.fail_next(status, count=4)
        with pytest.raises(error_type) as raised:
            asyncio.run(client.send("move-item", "GET", client.project_path("move-item")))
        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "move-item"

    def test_the_token_appears_in_no_log_record_return_value_or_error(
        self, client: GitLabIssueClient, gitlab_stand_in: GitLabStandIn, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        returned = asyncio.run(client.request("check-access", "GET", "/user", GitLabUser))
        gitlab_stand_in.fail_next(429, count=4)
        error_text: Optional[str] = None
        try:
            asyncio.run(client.send("read-project", "GET", client.project_path("read-project")))
        except SEProjectToolRateLimitedError as error:
            error_text = str(error)
        assert error_text is not None
        assert GitLabStandIn.TOKEN not in error_text
        assert GitLabStandIn.TOKEN not in repr(returned)
        assert GitLabStandIn.TOKEN not in caplog.text
