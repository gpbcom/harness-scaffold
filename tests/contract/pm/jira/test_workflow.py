from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, Dict, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.jira import JiraAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError, SEProjectToolTransitionError
from tests.contract.pm.jira.api.server import RecordedJiraApi


class TestJiraWorkflow:
    def _adapter(
        self,
        api: RecordedJiraApi,
        mapping: Optional[ColumnMapping],
        environment: Dict[str, str],
    ) -> JiraAdapter:
        return JiraAdapter(
            project=ProjectManagementConfig(
                tool=ProjectManagementTool.JIRA, site=api.site, project=RecordedJiraApi.KEY
            ),
            mapping=mapping,
            credentials=CredentialStore(environment=environment, masks=[]),
        )

    def _new_item(self, adapter: JiraAdapter) -> BoardItem:
        created = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T1.01", "First ticket", "Body.", [], None))
        assert isinstance(created, BoardItem)
        assert created.tool_id is not None
        return created

    def _transition_posts(self, api: RecordedJiraApi) -> int:
        return len(
            [request for request in api.requests if request[0] == "POST" and request[1].endswith("/transitions")]
        )

    @pytest.mark.parametrize("state", [state for state in ColumnMapping.STATES if state != TicketState.BACKLOG])
    def test_on_the_open_workflow_each_move_reads_back_its_column_with_one_transition(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        state: TicketState,
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None

        moved = asyncio.run(adapter.move_item(item.tool_id, state))

        assert moved.column == state
        assert asyncio.run(adapter.read_item(item.tool_id)).column == state
        assert self._transition_posts(jira_api) == 1

    def test_on_the_linear_workflow_a_move_from_backlog_to_running_walks_three_transitions(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow="linear")
        adapter = self._adapter(api, jira_mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None

        asyncio.run(adapter.move_item(item.tool_id, TicketState.RUNNING))

        assert self._transition_posts(api) == 3
        assert asyncio.run(adapter.read_item(item.tool_id)).column == TicketState.RUNNING

    def test_closing_an_item_from_ready_walks_to_done_and_keeps_the_assignee(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow="linear")
        adapter = self._adapter(api, jira_mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None
        account = asyncio.run(adapter.find_account("Account A"))
        assert account is not None
        asyncio.run(adapter.assign(item.tool_id, account))
        asyncio.run(adapter.move_item(item.tool_id, TicketState.READY))

        closed = asyncio.run(adapter.close_item(item.tool_id))

        assert closed.closed is True
        assert closed.column == TicketState.DONE
        assert closed.assignee is not None
        assert closed.assignee.id == account.id

    def test_a_move_no_transition_allows_names_the_statuses_and_leaves_the_issue_where_it_is(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow="linear")
        adapter = self._adapter(api, jira_mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None
        asyncio.run(adapter.move_item(item.tool_id, TicketState.RUNNING))

        with pytest.raises(SEProjectToolTransitionError) as caught:
            asyncio.run(adapter.move_item(item.tool_id, TicketState.BACKLOG))

        assert caught.value.adapter_id == "jira"
        assert caught.value.operation == "move_item"
        assert "In progress" in caught.value.cause
        assert "Backlog" in caught.value.cause
        assert "In review" in caught.value.cause
        assert asyncio.run(adapter.read_item(item.tool_id)).column == TicketState.RUNNING

    def test_a_move_from_done_on_the_linear_workflow_names_none_as_allowed(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow="linear")
        adapter = self._adapter(api, jira_mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None
        asyncio.run(adapter.close_item(item.tool_id))

        with pytest.raises(SEProjectToolTransitionError) as caught:
            asyncio.run(adapter.move_item(item.tool_id, TicketState.BACKLOG))

        assert "Done" in caught.value.cause
        assert "none" in caught.value.cause

    def test_check_columns_lists_the_state_whose_status_is_missing_and_warns(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        api = jira_api_with(missing_statuses=["Planned"])
        adapter = self._adapter(api, jira_mapping, jira_environment)

        with caplog.at_level(logging.WARNING):
            missing = asyncio.run(adapter.check_columns(jira_mapping))

        assert missing == [TicketState.PLANNED]
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert any("planned" in message and "Planned" in message for message in warnings)

    def test_a_move_to_a_missing_status_is_refused_without_any_transition(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(missing_statuses=["Planned"])
        adapter = self._adapter(api, jira_mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None

        with pytest.raises(SEProjectToolColumnError) as caught:
            asyncio.run(adapter.move_item(item.tool_id, TicketState.PLANNED))

        assert "planned" in caught.value.cause
        assert "Planned" in caught.value.cause
        assert self._transition_posts(api) == 0

    def test_columns_lists_the_six_statuses_in_order(
        self,
        jira_api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)

        assert asyncio.run(adapter.columns()) == [
            "Backlog",
            "Selected for development",
            "Planned",
            "In progress",
            "In review",
            "Done",
        ]

    def test_a_move_on_an_adapter_with_no_mapping_is_refused(
        self,
        jira_api: RecordedJiraApi,
        jira_environment: Dict[str, str],
    ) -> None:
        adapter = self._adapter(jira_api, None, jira_environment)

        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(adapter.move_item("HS-1", TicketState.RUNNING))

    def test_a_mapping_whose_case_differs_from_the_statuses_still_reads_back_its_column(
        self,
        jira_api: RecordedJiraApi,
        jira_environment: Dict[str, str],
    ) -> None:
        mapping = ColumnMapping(
            backlog="BACKLOG",
            ready="selected for development",
            planned="PLANNED",
            running="IN PROGRESS",
            in_review="in review",
            done="DONE",
        )
        adapter = self._adapter(jira_api, mapping, jira_environment)
        item = self._new_item(adapter)
        assert item.tool_id is not None

        moved = asyncio.run(adapter.move_item(item.tool_id, TicketState.RUNNING))

        assert moved.column == TicketState.RUNNING
        assert asyncio.run(adapter.read_item(item.tool_id)).column == TicketState.RUNNING
