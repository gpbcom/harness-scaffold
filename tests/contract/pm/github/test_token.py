from __future__ import annotations

import asyncio
import logging
from typing import List

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError, SEProjectToolUnauthorizedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.github.recording.api import RecordedGitHubApi
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestGitHubProjectToken:
    VARIABLE = "HSCAFFOLD_GITHUB_TOKEN"

    def _adapter(
        self,
        api: RecordedGitHubApi,
        store: CredentialStore,
        project_config: ProjectManagementConfig,
        mapping: ColumnMapping,
    ) -> GitHubProjectAdapter:
        client = GitHubApiClient(api.graphql_url, api.rest_url, store=store)
        return GitHubProjectAdapter(project=project_config, mapping=mapping, client=client)

    def _empty_store(self) -> CredentialStore:
        return CredentialStore(environment={}, backend=StandInKeyring(), masks=[])

    def test_the_token_of_the_environment_is_sent_as_a_bearer_token(
        self, recorded_api: RecordedGitHubApi, github_adapter: GitHubProjectAdapter, token: str
    ) -> None:
        asyncio.run(github_adapter.ensure_project())
        assert recorded_api.authorizations
        assert set(recorded_api.authorizations) == {"bearer " + token}

    def test_the_token_of_the_keyring_is_sent_when_the_environment_has_none(
        self,
        recorded_api: RecordedGitHubApi,
        project_config: ProjectManagementConfig,
        column_mapping: ColumnMapping,
        token: str,
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "github")] = token
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        adapter = self._adapter(recorded_api, store, project_config, column_mapping)
        asyncio.run(adapter.ensure_project())
        assert set(recorded_api.authorizations) == {"bearer " + token}

    @pytest.mark.parametrize("operation", ["ensure_project", "create_item", "move_item"])
    def test_a_missing_token_is_refused_by_name_before_any_request(
        self,
        operation: str,
        recorded_api: RecordedGitHubApi,
        project_config: ProjectManagementConfig,
        column_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(recorded_api, self._empty_store(), project_config, column_mapping)
        calls = {
            "ensure_project": lambda: asyncio.run(adapter.ensure_project()),
            "create_item": lambda: asyncio.run(
                adapter.create_item(BoardItemKind.TICKET, "T1.01", "T1.01 A", "Body", [], None)
            ),
            "move_item": lambda: asyncio.run(adapter.move_item("I_missing", TicketState.READY)),
        }
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            calls[operation]()
        assert raised.value.adapter_id == "github-projects"
        message = str(raised.value)
        assert "github" in message
        assert self.VARIABLE in message
        assert "hscaffold credentials set github" in message
        assert recorded_api.operations == []

    def test_the_token_appears_nowhere_in_a_full_run(
        self,
        github_adapter: GitHubProjectAdapter,
        token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        texts: List[str] = []
        board = asyncio.run(github_adapter.ensure_project())
        item = asyncio.run(github_adapter.create_item(BoardItemKind.TICKET, "T1.01", "T1.01 A", "Body", [], None))
        assert not isinstance(item, Degradation)
        assert item.tool_id is not None
        moved = asyncio.run(github_adapter.move_item(item.tool_id, TicketState.READY))
        assigned = asyncio.run(
            github_adapter.assign(item.tool_id, ToolAccount(id="account-a", display_name="Account A"))
        )
        read = asyncio.run(github_adapter.read_item(item.tool_id))
        listed = asyncio.run(github_adapter.list_items())
        filed = asyncio.run(github_adapter.file_issue("A bug", "Details", [], "fingerprint-1", FiledIssueKind.BUG))
        for value in (board, item, moved, assigned, read, filed, *listed):
            assert not isinstance(value, list)
            texts.append(value.model_dump_json())
        texts.extend(record.getMessage() for record in caplog.records)
        texts.extend(str(record.exc_info) for record in caplog.records)
        assert caplog.records
        assert all(token not in text for text in texts)

    def test_the_token_appears_in_no_error(
        self,
        recorded_api: RecordedGitHubApi,
        github_adapter: GitHubProjectAdapter,
        token: str,
    ) -> None:
        recorded_api.fail_next(401, '{"message": "Bad credentials"}')
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(github_adapter.ensure_project())
        assert token not in str(raised.value)

    def test_check_access_reports_the_account_and_the_scopes(self, github_adapter: GitHubProjectAdapter) -> None:
        result = asyncio.run(github_adapter.check_access())
        assert result == AccessCheck(
            account=ToolAccount(id="viewer-1", display_name="The Octocat"),
            granted=["project", "repo"],
            needed=["project", "repo"],
        )
        assert isinstance(result, AccessCheck)
        assert result.missing == []

    @pytest.mark.parametrize(("scopes", "missing"), [("repo", ["project"]), ("project", ["repo"])])
    def test_check_access_names_the_missing_scopes(
        self,
        scopes: str,
        missing: List[str],
        token: str,
        project_config: ProjectManagementConfig,
        column_mapping: ColumnMapping,
    ) -> None:
        api = RecordedGitHubApi(scopes=scopes)
        api.start()
        try:
            store = CredentialStore(environment={self.VARIABLE: token}, backend=StandInKeyring(), masks=[])
            config = ProjectManagementConfig(
                tool=ProjectManagementTool.GITHUB_PROJECTS, site=api.site, project="Roadmap"
            )
            result = asyncio.run(self._adapter(api, store, config, column_mapping).check_access())
        finally:
            api.stop()
        assert isinstance(result, AccessCheck)
        assert result.missing == missing

    def test_check_access_degrades_when_github_gives_no_scopes(self, token: str, column_mapping: ColumnMapping) -> None:
        api = RecordedGitHubApi(scopes=None)
        api.start()
        try:
            store = CredentialStore(environment={self.VARIABLE: token}, backend=StandInKeyring(), masks=[])
            config = ProjectManagementConfig(
                tool=ProjectManagementTool.GITHUB_PROJECTS, site=api.site, project="Roadmap"
            )
            result = asyncio.run(self._adapter(api, store, config, column_mapping).check_access())
        finally:
            api.stop()
        assert isinstance(result, Degradation)
        assert result.operation == "check_access"
        assert result.adapter == "github-projects"
        assert "project" in result.instead
        assert "repo" in result.instead

    def test_the_adapter_reads_the_github_credential(self) -> None:
        assert GitHubProjectAdapter.CREDENTIAL is CredentialName.GITHUB

    def test_every_feature_declares_its_scopes_and_the_project_scope_is_among_them(self) -> None:
        scopes = GitHubProjectAdapter.TOKEN_SCOPES
        assert scopes
        assert all(isinstance(needed, tuple) and needed for needed in scopes.values())
        assert any("project" in needed for needed in scopes.values())

    def test_a_project_without_a_site_is_refused_when_used_not_when_built(self) -> None:
        adapter = GitHubProjectAdapter(project=ProjectManagementConfig(tool=ProjectManagementTool.GITHUB_PROJECTS))
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(adapter.ensure_project())
        assert "project-management.site" in str(raised.value)
