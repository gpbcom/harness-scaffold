from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.linear.linear import LinearAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError, SEProjectToolTransitionError
from hscaffold.model.extension.adapter.pm.linear.answer.issue.issue import LinearIssueAnswer
from tests.contract.pm.linear.fake.server import LinearStandIn


class TestLinearMove:
    STATE_NAMES = {
        TicketState.BACKLOG: "Backlog",
        TicketState.READY: "Ready",
        TicketState.PLANNED: "Planned",
        TicketState.RUNNING: "Running",
        TicketState.IN_REVIEW: "In review",
        TicketState.DONE: "Done",
    }

    def _create(self, adapter: LinearAdapter) -> str:
        created = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", [], None))
        assert isinstance(created, BoardItem)
        assert created.tool_id is not None
        return created.tool_id

    def _state_name(self, adapter: LinearAdapter, tool_id: str) -> str:
        answer = asyncio.run(
            adapter.client.execute("read", "Issue", LinearGraphqlClient.ISSUE, {"id": tool_id}, LinearIssueAnswer)
        )
        return answer.issue.state.name

    def _updates(self, stand_in: LinearStandIn) -> List[str]:
        return [
            str(request["operationName"]) for request in stand_in.requests if request["operationName"] == "IssueUpdate"
        ]

    def _doing_mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Doing", in_review="In review", done="Done"
        )

    @pytest.mark.parametrize("state", list(TicketState))
    def test_a_move_sets_the_team_state_that_carries_the_mapped_name(
        self, linear_adapter: LinearAdapter, state: TicketState
    ) -> None:
        tool_id = self._create(linear_adapter)

        moved = asyncio.run(linear_adapter.move_item(tool_id, state))

        assert isinstance(moved, BoardItem)
        assert moved.column == state
        read = asyncio.run(linear_adapter.read_item(tool_id))
        assert isinstance(read, BoardItem)
        assert read.column == state
        assert self._state_name(linear_adapter, tool_id) == self.STATE_NAMES[state]

    def test_a_missing_state_is_refused_naming_the_state_and_the_column(
        self, linear_project: ProjectManagementConfig, linear_client: LinearGraphqlClient
    ) -> None:
        adapter = LinearAdapter(project=linear_project, mapping=self._doing_mapping(), client=linear_client)
        tool_id = self._create(adapter)

        with pytest.raises(SEProjectToolColumnError) as caught:
            asyncio.run(adapter.move_item(tool_id, TicketState.RUNNING))

        assert "running" in str(caught.value)
        assert "Doing" in str(caught.value)

    def test_a_missing_state_sends_no_update_and_leaves_the_item_where_it_was(
        self,
        linear_project: ProjectManagementConfig,
        linear_client: LinearGraphqlClient,
        linear_stand_in: LinearStandIn,
    ) -> None:
        adapter = LinearAdapter(project=linear_project, mapping=self._doing_mapping(), client=linear_client)
        tool_id = self._create(adapter)
        before = self._state_name(adapter, tool_id)
        sent = len(self._updates(linear_stand_in))

        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(adapter.move_item(tool_id, TicketState.RUNNING))

        assert len(self._updates(linear_stand_in)) == sent
        assert self._state_name(adapter, tool_id) == before

    def test_check_columns_names_the_state_whose_column_the_team_lacks(
        self, linear_project: ProjectManagementConfig, linear_client: LinearGraphqlClient
    ) -> None:
        adapter = LinearAdapter(project=linear_project, mapping=self._doing_mapping(), client=linear_client)

        assert asyncio.run(adapter.check_columns(self._doing_mapping())) == [TicketState.RUNNING]

    def test_check_columns_returns_nothing_for_the_full_mapping(
        self, linear_adapter: LinearAdapter, column_mapping: ColumnMapping
    ) -> None:
        assert asyncio.run(linear_adapter.check_columns(column_mapping)) == []

    def test_check_columns_warns_naming_the_state_and_the_column(
        self,
        linear_project: ProjectManagementConfig,
        linear_client: LinearGraphqlClient,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        adapter = LinearAdapter(project=linear_project, mapping=self._doing_mapping(), client=linear_client)

        with caplog.at_level(logging.WARNING):
            asyncio.run(adapter.check_columns(self._doing_mapping()))

        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert any("running" in message and "Doing" in message for message in warnings)

    def test_columns_lists_the_seven_team_states(self, linear_adapter: LinearAdapter) -> None:
        columns = asyncio.run(linear_adapter.columns())

        assert columns == ["Backlog", "Ready", "Planned", "Running", "In review", "Done", "Canceled"]

    def test_a_forbidden_move_raises_a_transition_error_and_the_item_stays(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn
    ) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.move_item(tool_id, TicketState.BACKLOG))
        linear_stand_in.forbid("Backlog", "Done")

        with pytest.raises(SEProjectToolTransitionError) as caught:
            asyncio.run(linear_adapter.move_item(tool_id, TicketState.DONE))

        assert caught.value.adapter_id == "linear"
        assert caught.value.operation == "move_item"
        assert "Backlog" in str(caught.value)
        assert "Done" in str(caught.value)
        assert self._state_name(linear_adapter, tool_id) == "Backlog"

    def test_other_moves_still_work_when_one_is_forbidden(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn
    ) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.move_item(tool_id, TicketState.BACKLOG))
        linear_stand_in.forbid("Backlog", "Done")

        moved = asyncio.run(linear_adapter.move_item(tool_id, TicketState.READY))

        assert isinstance(moved, BoardItem)
        assert moved.column == TicketState.READY

    def test_an_adapter_with_no_mapping_raises_a_column_error(
        self, linear_project: ProjectManagementConfig, linear_client: LinearGraphqlClient
    ) -> None:
        adapter = LinearAdapter(project=linear_project, mapping=None, client=linear_client)
        tool_id = self._create(
            LinearAdapter(project=linear_project, mapping=self._doing_mapping(), client=linear_client)
        )

        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(adapter.move_item(tool_id, TicketState.READY))

    def test_close_item_puts_the_item_in_done_and_closed(self, linear_adapter: LinearAdapter) -> None:
        tool_id = self._create(linear_adapter)

        closed = asyncio.run(linear_adapter.close_item(tool_id))

        assert isinstance(closed, BoardItem)
        assert closed.closed is True
        assert closed.column == TicketState.DONE
        assert self._state_name(linear_adapter, tool_id) == "Done"
