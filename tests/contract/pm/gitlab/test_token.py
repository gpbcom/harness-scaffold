from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigCredential
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
from tests.contract.pm.gitlab.fake.server import GitLabStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestGitLabToken:
    def _store_with(self, token: str) -> CredentialStore:
        keyring = StandInKeyring()
        keyring.entries[(CredentialStore.SERVICE, CredentialName.GITLAB.value)] = token
        return CredentialStore(environment={}, backend=keyring, masks=[])

    def _adapter_with(
        self, store: CredentialStore, stand_in: GitLabStandIn, project: ProjectManagementConfig
    ) -> GitLabIssueAdapter:
        client = GitLabIssueClient(site=stand_in.url, project=GitLabStandIn.PROJECT, store=store, retry_wait_s=0.0)
        return GitLabIssueAdapter(project=project, client=client)

    @pytest.fixture
    def second_stand_in(self) -> Iterator[GitLabStandIn]:
        stand_in = GitLabStandIn(Path(__file__).parent / "recording" / "project.json")
        stand_in.listen()
        yield stand_in
        stand_in.close()

    def test_every_request_carries_the_token(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        asyncio.run(gitlab_adapter.check_access())
        asyncio.run(gitlab_adapter.list_items())
        assert gitlab_stand_in.tokens
        assert set(gitlab_stand_in.tokens) == {GitLabStandIn.TOKEN}

    def test_the_calls_go_to_the_site_and_the_project_of_the_configuration(
        self,
        gitlab_stand_in: GitLabStandIn,
        second_stand_in: GitLabStandIn,
        gitlab_project: ProjectManagementConfig,
        gitlab_store: CredentialStore,
    ) -> None:
        first = self._adapter_with(gitlab_store, gitlab_stand_in, gitlab_project)
        other = GitLabIssueAdapter(
            project=gitlab_project,
            client=GitLabIssueClient(
                site=second_stand_in.url, project="acme/missing", store=gitlab_store, retry_wait_s=0.0
            ),
        )
        asyncio.run(first.list_items())
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(other.ensure_project())
        assert gitlab_stand_in.requests
        assert second_stand_in.requests
        assert all(
            str(request["path"]).startswith(f"/projects/{GitLabStandIn.PROJECT}")
            for request in gitlab_stand_in.requests
            if str(request["path"]).startswith("/projects")
        )
        assert any(str(request["path"]).startswith("/projects/acme/missing") for request in second_stand_in.requests)
        assert not any("acme/missing" in str(request["path"]) for request in gitlab_stand_in.requests)

    def test_both_gitlab_adapters_read_the_same_entry_of_the_store(self, gitlab_stand_in: GitLabStandIn) -> None:
        keyring = StandInKeyring()
        keyring.entries[(CredentialStore.SERVICE, CredentialName.GITLAB.value)] = GitLabStandIn.TOKEN
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        issues = GitLabIssueClient(
            site=gitlab_stand_in.url, project=GitLabStandIn.PROJECT, store=store, retry_wait_s=0.0
        )
        host = GitLabApi(gitlab_stand_in.url, GitLabStandIn.PROJECT, store)
        asyncio.run(issues.request("read-user", "GET", "/user", GitLabUser))
        asyncio.run(host.user("read-user"))
        assert len(gitlab_stand_in.tokens) >= 2
        assert set(gitlab_stand_in.tokens) == {GitLabStandIn.TOKEN}

    def test_the_token_comes_from_the_keyring_when_the_environment_has_none(
        self, gitlab_stand_in: GitLabStandIn, gitlab_project: ProjectManagementConfig
    ) -> None:
        adapter = self._adapter_with(self._store_with(GitLabStandIn.TOKEN), gitlab_stand_in, gitlab_project)
        access = asyncio.run(adapter.check_access())
        assert isinstance(access, AccessCheck)
        assert access.account is not None
        assert access.account.id == "harness-bot"
        assert set(gitlab_stand_in.tokens) == {GitLabStandIn.TOKEN}

    def test_the_environment_variable_wins_over_the_keyring(
        self, gitlab_stand_in: GitLabStandIn, gitlab_project: ProjectManagementConfig
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[(CredentialStore.SERVICE, CredentialName.GITLAB.value)] = "glpat-keyring-9999999999"
        store = CredentialStore(environment={"HSCAFFOLD_GITLAB_TOKEN": GitLabStandIn.TOKEN}, backend=keyring, masks=[])
        adapter = self._adapter_with(store, gitlab_stand_in, gitlab_project)
        asyncio.run(adapter.check_access())
        assert set(gitlab_stand_in.tokens) == {GitLabStandIn.TOKEN}

    def test_harness_yaml_cannot_hold_a_token(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as error:
            ProjectManagementConfig.model_validate({"tool": "gitlab", "token": GitLabStandIn.TOKEN})
        assert "project-management.token" in error.value.cause
        assert GitLabStandIn.TOKEN not in str(error.value)

    def test_a_missing_token_is_refused_naming_the_variable_and_the_command_and_sends_nothing(
        self, gitlab_stand_in: GitLabStandIn, gitlab_project: ProjectManagementConfig
    ) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        adapter = self._adapter_with(store, gitlab_stand_in, gitlab_project)
        with pytest.raises(SEProjectToolUnauthorizedError) as error:
            asyncio.run(adapter.check_access())
        text = str(error.value)
        assert error.value.adapter_id == "gitlab"
        assert "HSCAFFOLD_GITLAB_TOKEN" in text
        assert "hscaffold credentials set gitlab" in text
        assert gitlab_stand_in.requests == []

    def test_a_wrong_token_is_refused_and_never_echoed(
        self, gitlab_stand_in: GitLabStandIn, gitlab_project: ProjectManagementConfig
    ) -> None:
        wrong = "glpat-wrong-token-0000"
        store = CredentialStore(environment={"HSCAFFOLD_GITLAB_TOKEN": wrong}, backend=StandInKeyring(), masks=[])
        adapter = self._adapter_with(store, gitlab_stand_in, gitlab_project)
        with pytest.raises(SEProjectToolUnauthorizedError) as error:
            asyncio.run(adapter.check_access())
        assert wrong not in str(error.value)

    def test_the_token_is_in_no_log_record_no_answer_and_no_error(
        self,
        gitlab_adapter: GitLabIssueAdapter,
        gitlab_stand_in: GitLabStandIn,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        token = GitLabStandIn.TOKEN
        texts: List[str] = []
        asyncio.run(gitlab_adapter.ensure_project())
        epic = asyncio.run(gitlab_adapter.create_item(BoardItemKind.EPIC, "E1.1", "Epic", "Body", ["epic"], None))
        ticket = asyncio.run(
            gitlab_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", ["ticket"], None)
        )
        assert isinstance(epic, BoardItem)
        assert isinstance(ticket, BoardItem)
        assert epic.tool_id is not None
        assert ticket.tool_id is not None
        answers = [
            epic,
            ticket,
            asyncio.run(gitlab_adapter.check_access()),
            asyncio.run(gitlab_adapter.link(LinkKind.PARENT, ticket.tool_id, epic.tool_id)),
            asyncio.run(gitlab_adapter.move_item(ticket.tool_id, TicketState.READY)),
            asyncio.run(gitlab_adapter.file_issue("Broken", "Details", ["bug"], "fp-1", FiledIssueKind.BUG)),
        ]
        account = asyncio.run(gitlab_adapter.find_account("alice"))
        assert account is not None
        answers.append(asyncio.run(gitlab_adapter.assign(ticket.tool_id, account)))
        texts.extend(answer.model_dump_json() for answer in answers if answer is not None)
        gitlab_stand_in.fail_next(400)
        with pytest.raises(SEProjectToolRefusedError) as refusal:
            asyncio.run(gitlab_adapter.create_item(BoardItemKind.TICKET, "T1.02", "Other", "Body", [], None))
        texts.append(str(refusal.value))
        assert token not in "\n".join(texts)
        assert all(token not in record.getMessage() for record in caplog.records)

    def test_two_rate_limits_are_retried_and_the_call_succeeds(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        asyncio.run(gitlab_adapter.ensure_project())
        gitlab_stand_in.fail_next(429, count=2)
        item = asyncio.run(gitlab_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", [], None))
        assert isinstance(item, BoardItem)
        assert item.roadmap_id == "T1.01"

    def test_four_rate_limits_are_refused_as_rate_limited(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        asyncio.run(gitlab_adapter.ensure_project())
        gitlab_stand_in.fail_next(429, count=4)
        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(gitlab_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", [], None))

    def test_a_closed_stand_in_is_unreachable(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        gitlab_stand_in.close()
        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(gitlab_adapter.check_access())
