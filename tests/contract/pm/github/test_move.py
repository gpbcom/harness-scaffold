from __future__ import annotations

# Standard library imports
import asyncio
from typing import Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolColumnError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.github.recording.api import RecordedGitHubApi


class TestGitHubProjectMove:
    ACCOUNT_A = ToolAccount(id="account-a", display_name="Account A")
    ACCOUNT_B = ToolAccount(id="account-b", display_name="Account B")

    @pytest.fixture
    def other_api(self) -> Iterator[RecordedGitHubApi]:
        api = RecordedGitHubApi(columns=("Todo", "In Progress", "Done"))
        api.start()
        yield api
        api.stop()

    @pytest.fixture
    def other_adapter(
        self, other_api: RecordedGitHubApi, credential_store: CredentialStore, column_mapping: ColumnMapping
    ) -> GitHubProjectAdapter:
        client = GitHubApiClient(other_api.graphql_url, other_api.rest_url, store=credential_store)
        config = ProjectManagementConfig(
            tool=ProjectManagementTool.GITHUB_PROJECTS, site=other_api.site, project="Roadmap"
        )
        return GitHubProjectAdapter(project=config, mapping=column_mapping, client=client)

    def a_ticket(self, adapter: GitHubProjectAdapter) -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T1.01", "First ticket", "Body.", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def sent_since(self, api: RecordedGitHubApi, start: int) -> List[str]:
        return api.operations[start:]

    @pytest.mark.parametrize("state", ColumnMapping.STATES)
    def test_a_move_puts_the_status_in_the_column_of_the_mapping(
        self,
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
        column_mapping: ColumnMapping,
        state: TicketState,
    ) -> None:
        item_id = self.a_ticket(github_adapter)

        moved = asyncio.run(github_adapter.move_item(item_id, state))

        assert isinstance(moved, BoardItem)
        statuses = recorded_api.projects()[0]["statuses"]
        assert isinstance(statuses, dict)
        assert statuses[item_id] == column_mapping.column_for(state)
        read = asyncio.run(github_adapter.read_item(item_id))
        assert isinstance(read, BoardItem)
        assert read.column == state

    @pytest.mark.parametrize("state", ColumnMapping.STATES)
    def test_a_move_sends_at_most_three_requests_the_first_one_included(
        self,
        github_adapter: GitHubProjectAdapter,
        recorded_api: RecordedGitHubApi,
        project_config: ProjectManagementConfig,
        column_mapping: ColumnMapping,
        github_client: GitHubApiClient,
        state: TicketState,
    ) -> None:
        item_id = self.a_ticket(github_adapter)
        fresh = GitHubProjectAdapter(project=project_config, mapping=column_mapping, client=github_client)
        before = len(recorded_api.operations)

        asyncio.run(fresh.move_item(item_id, state))

        sent = self.sent_since(recorded_api, before)
        assert len(sent) <= 3
        assert "AddAssignees" not in sent
        assert "RemoveAssignees" not in sent

    def test_the_columns_of_the_project_are_listed(self, other_adapter: GitHubProjectAdapter) -> None:
        assert asyncio.run(other_adapter.columns()) == ["Todo", "In Progress", "Done"]

    def test_the_columns_the_status_field_lacks_are_listed_in_board_order(
        self, other_adapter: GitHubProjectAdapter, column_mapping: ColumnMapping
    ) -> None:
        assert asyncio.run(other_adapter.check_columns(column_mapping)) == [
            TicketState.BACKLOG,
            TicketState.READY,
            TicketState.PLANNED,
            TicketState.RUNNING,
            TicketState.IN_REVIEW,
        ]

    def test_a_move_to_a_missing_column_names_its_state_and_column(self, other_adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(other_adapter)

        with pytest.raises(SEProjectToolColumnError) as caught:
            asyncio.run(other_adapter.move_item(item_id, TicketState.READY))

        assert caught.value.adapter_id == "github-projects"
        assert caught.value.operation == "move_item"
        assert "ready" in str(caught.value)
        assert "Ready" in str(caught.value)

    def test_a_move_to_a_missing_column_sends_no_status_and_changes_nothing(
        self, other_adapter: GitHubProjectAdapter, other_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(other_adapter)
        statuses_before = other_api.projects()[0]["statuses"]

        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(other_adapter.move_item(item_id, TicketState.READY))

        assert "SetStatus" not in other_api.operations
        assert other_api.projects()[0]["statuses"] == statuses_before

    def test_an_adapter_with_no_mapping_refuses_a_move(
        self,
        github_adapter: GitHubProjectAdapter,
        project_config: ProjectManagementConfig,
        github_client: GitHubApiClient,
        recorded_api: RecordedGitHubApi,
    ) -> None:
        item_id = self.a_ticket(github_adapter)
        unmapped = GitHubProjectAdapter(project=project_config, client=github_client)

        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(unmapped.move_item(item_id, TicketState.READY))

        assert "SetStatus" not in recorded_api.operations

    def test_a_claimed_item_keeps_its_assignee_after_a_move_and_a_close(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(github_adapter)
        asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_A))

        asyncio.run(github_adapter.move_item(item_id, TicketState.RUNNING))
        closed = asyncio.run(github_adapter.close_item(item_id))

        assert isinstance(closed, BoardItem)
        assert closed.closed is True
        assert closed.assignee is not None
        assert closed.assignee.id == "account-a"
        issue = recorded_api.issues()[0]
        assert issue["assignees"] == ["account-a"]
        assert issue["closed"] is True

    def test_a_move_keeps_the_assignee_on_the_item_it_returns(self, github_adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(github_adapter)
        asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_A))

        moved = asyncio.run(github_adapter.move_item(item_id, TicketState.RUNNING))

        assert isinstance(moved, BoardItem)
        assert moved.assignee is not None
        assert moved.assignee.id == "account-a"

    def test_another_account_cannot_take_a_claimed_item(self, github_adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(github_adapter)
        asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_A))

        with pytest.raises(SEProjectToolClaimedError) as caught:
            asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_B))

        assert "Account A" in str(caught.value) or "account-a" in str(caught.value)

    def test_the_holder_assigning_again_sends_no_new_assignment(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(github_adapter)
        asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_A))
        before = recorded_api.operations.count("AddAssignees")

        again = asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_A))

        assert isinstance(again, BoardItem)
        assert again.assignee is not None
        assert again.assignee.id == "account-a"
        assert recorded_api.operations.count("AddAssignees") == before

    def test_unassign_removes_the_assignee(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(github_adapter)
        asyncio.run(github_adapter.assign(item_id, self.ACCOUNT_A))

        asyncio.run(github_adapter.unassign(item_id))

        assert recorded_api.issues()[0]["assignees"] == []

    def test_unassign_sends_no_request_when_there_is_no_assignee(
        self, github_adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(github_adapter)

        asyncio.run(github_adapter.unassign(item_id))

        assert "RemoveAssignees" not in recorded_api.operations

    def test_an_account_is_found_by_its_handle(self, github_adapter: GitHubProjectAdapter) -> None:
        account = asyncio.run(github_adapter.find_account("account-a"))

        assert account is not None
        assert account.handle == "account-a"

    def test_an_unknown_handle_finds_no_account(self, github_adapter: GitHubProjectAdapter) -> None:
        assert asyncio.run(github_adapter.find_account("nobody")) is None
