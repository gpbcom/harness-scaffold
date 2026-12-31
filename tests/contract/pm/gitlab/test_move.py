from __future__ import annotations

# Standard library imports
import asyncio
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.gitlab.fake.server import GitLabStandIn

ISSUES = f"/projects/{GitLabStandIn.PROJECT}/issues"
IMPLICIT_COLUMNS = ("Open", "Closed")


class TestGitLabMove:
    def _adapter(
        self, project: ProjectManagementConfig, client: GitLabIssueClient, mapping: ColumnMapping
    ) -> GitLabIssueAdapter:
        adapter = GitLabIssueAdapter(project=project, mapping=mapping, client=client)
        asyncio.run(adapter.ensure_project())
        return adapter

    def _create(self, adapter: GitLabIssueAdapter, labels: List[str]) -> str:
        item = asyncio.run(
            adapter.create_item(
                kind=BoardItemKind.TICKET,
                roadmap_id="T4.11",
                title="Move a card",
                body="The body.",
                labels=labels,
                milestone=None,
            )
        )
        assert isinstance(item, BoardItem)
        assert item.tool_id
        return str(item.tool_id)

    def _issue(self, client: GitLabIssueClient, tool_id: str) -> GitLabIssue:
        return asyncio.run(client.request("read-issue", "GET", client.issue_path("read-issue", tool_id), GitLabIssue))

    def _labels(self, client: GitLabIssueClient, tool_id: str) -> List[str]:
        return self._issue(client, tool_id).labels

    def _puts(self, stand_in: GitLabStandIn, tool_id: str) -> int:
        return stand_in.count("PUT", f"{ISSUES}/{tool_id}")

    def _column_labels(self, mapping: ColumnMapping) -> List[str]:
        names = [mapping.column_for(state) for state in ColumnMapping.STATES]
        return [name for name in names if name not in IMPLICIT_COLUMNS]

    @pytest.mark.parametrize("mapping_name", ["column_mapping", "scoped_mapping"])
    @pytest.mark.parametrize("state", ColumnMapping.STATES, ids=[state.value for state in ColumnMapping.STATES])
    def test_a_move_leaves_exactly_one_column_label_and_reads_back_as_the_state(
        self,
        request: pytest.FixtureRequest,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        mapping_name: str,
        state: TicketState,
    ) -> None:
        mapping = request.getfixturevalue(mapping_name)
        adapter = self._adapter(gitlab_project, gitlab_client, mapping)
        tool_id = self._create(adapter, [])
        for earlier in ColumnMapping.STATES:
            asyncio.run(adapter.move_item(tool_id, earlier))
        item = asyncio.run(adapter.move_item(tool_id, state))
        column = mapping.column_for(state)
        expected = [] if column in IMPLICIT_COLUMNS else [column]
        present = [label for label in self._labels(gitlab_client, tool_id) if label in self._column_labels(mapping)]
        read = asyncio.run(adapter.read_item(tool_id))
        assert present == expected
        assert isinstance(item, BoardItem)
        assert isinstance(read, BoardItem)
        assert item.column == state
        assert read.column == state

    def test_a_move_removes_an_unmapped_label_of_the_same_scope_and_keeps_one_added_by_hand(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        scoped_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(gitlab_project, gitlab_client, scoped_mapping)
        tool_id = self._create(adapter, ["status::blocked", "by-hand"])
        asyncio.run(adapter.move_item(tool_id, TicketState.RUNNING))
        labels = self._labels(gitlab_client, tool_id)
        assert "status::blocked" not in labels
        assert "by-hand" in labels
        assert "status::running" in labels

    def test_done_closes_the_issue_and_a_move_back_reopens_it(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        column_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(gitlab_project, gitlab_client, column_mapping)
        tool_id = self._create(adapter, [])
        asyncio.run(adapter.move_item(tool_id, TicketState.DONE))
        assert self._issue(gitlab_client, tool_id).state == "closed"
        asyncio.run(adapter.move_item(tool_id, TicketState.RUNNING))
        assert self._issue(gitlab_client, tool_id).state == "opened"

    def test_a_move_is_one_put(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
        column_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(gitlab_project, gitlab_client, column_mapping)
        tool_id = self._create(adapter, [])
        before = self._puts(gitlab_stand_in, tool_id)
        asyncio.run(adapter.move_item(tool_id, TicketState.READY))
        assert self._puts(gitlab_stand_in, tool_id) - before == 1

    def test_an_adapter_with_no_mapping_cannot_move_an_item_and_sends_no_put(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
    ) -> None:
        adapter = GitLabIssueAdapter(project=gitlab_project, client=gitlab_client)
        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(adapter.move_item("1", TicketState.READY))
        assert [request for request in gitlab_stand_in.requests if request["method"] == "PUT"] == []

    def test_a_move_to_a_column_the_board_lacks_names_the_state_and_the_column_and_sends_no_put(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
    ) -> None:
        mapping = ColumnMapping(
            backlog="Backlog",
            ready="Blocked",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Done",
        )
        adapter = GitLabIssueAdapter(project=gitlab_project, mapping=mapping, client=gitlab_client)
        tool_id = self._create(adapter, [])
        with pytest.raises(SEProjectToolColumnError) as raised:
            asyncio.run(adapter.move_item(tool_id, TicketState.READY))
        assert "ready" in str(raised.value)
        assert "Blocked" in str(raised.value)
        assert raised.value.operation == "move_item"
        assert self._puts(gitlab_stand_in, tool_id) == 0

    def test_two_states_on_one_column_are_allowed(
        self, gitlab_project: ProjectManagementConfig, gitlab_client: GitLabIssueClient
    ) -> None:
        mapping = ColumnMapping(
            backlog="Backlog",
            ready="Ready",
            planned="Ready",
            running="Running",
            in_review="In review",
            done="Done",
        )
        adapter = self._adapter(gitlab_project, gitlab_client, mapping)
        tool_id = self._create(adapter, [])
        asyncio.run(adapter.move_item(tool_id, TicketState.PLANNED))
        assert "Ready" in self._labels(gitlab_client, tool_id)

    def test_an_issue_closed_by_hand_reads_as_done(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        column_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(gitlab_project, gitlab_client, column_mapping)
        tool_id = self._create(adapter, [])
        asyncio.run(
            gitlab_client.send(
                "close-by-hand",
                "PUT",
                gitlab_client.issue_path("close-by-hand", tool_id),
                body={"state_event": "close"},
            )
        )
        read = asyncio.run(adapter.read_item(tool_id))
        assert isinstance(read, BoardItem)
        assert read.column == TicketState.DONE
        assert read.closed is True

    def test_closing_an_item_closes_the_issue_and_keeps_the_assignee_out_of_the_request(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
        column_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(gitlab_project, gitlab_client, column_mapping)
        tool_id = self._create(adapter, [])
        asyncio.run(adapter.assign(tool_id, ToolAccount(id="account-a", display_name="Account A")))
        gitlab_stand_in.requests.clear()
        item = asyncio.run(adapter.close_item(tool_id))
        issue = self._issue(gitlab_client, tool_id)
        assert issue.state == "closed"
        assert [assignee.username for assignee in issue.assignees] == ["account-a"]
        assert isinstance(item, BoardItem)
        assert item.closed is True
        for body in gitlab_stand_in.bodies("PUT", f"{ISSUES}/{tool_id}"):
            assert "assignee_ids" not in body

    def test_no_put_of_a_move_sends_assignee_ids(
        self,
        gitlab_project: ProjectManagementConfig,
        gitlab_client: GitLabIssueClient,
        gitlab_stand_in: GitLabStandIn,
        column_mapping: ColumnMapping,
    ) -> None:
        adapter = self._adapter(gitlab_project, gitlab_client, column_mapping)
        tool_id = self._create(adapter, [])
        for state in ColumnMapping.STATES:
            asyncio.run(adapter.move_item(tool_id, state))
        bodies = gitlab_stand_in.bodies("PUT", f"{ISSUES}/{tool_id}")
        assert len(bodies) == len(ColumnMapping.STATES)
        assert all("assignee_ids" not in body for body in bodies)
