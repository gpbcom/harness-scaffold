from __future__ import annotations

import asyncio
import logging
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError, SEProjectToolTransitionError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.shortcut.fake.server import ShortcutStandIn

STATE_IDS = {
    TicketState.BACKLOG: 501,
    TicketState.READY: 502,
    TicketState.PLANNED: 503,
    TicketState.RUNNING: 504,
    TicketState.IN_REVIEW: 505,
    TicketState.DONE: 506,
}


class TestShortcutMove:
    def _create(self, adapter: ShortcutAdapter) -> str:
        item = asyncio.run(
            adapter.create_item(
                kind=BoardItemKind.TICKET,
                roadmap_id="T4.15",
                title="Move a card",
                body="The body.",
                labels=[],
                milestone=None,
            )
        )
        assert isinstance(item, BoardItem)
        tool_id = item.tool_id
        assert tool_id
        return str(tool_id)

    def _story(self, client: ShortcutRestClient, tool_id: str) -> Dict[str, JsonValue]:
        story = asyncio.run(client.request("read-story", "GET", f"/stories/{tool_id}"))
        assert isinstance(story, dict)
        return story

    def _puts(self, stand_in: ShortcutStandIn) -> List[Dict[str, JsonValue]]:
        return [request for request in stand_in.requests if request["method"] == "PUT"]

    def _blocked_mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog",
            ready="Blocked",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Done",
        )

    @pytest.mark.parametrize("state", ColumnMapping.STATES, ids=[state.value for state in ColumnMapping.STATES])
    def test_a_move_sets_the_workflow_state_of_that_name_and_the_item_reads_that_column(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient, state: TicketState
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        item = asyncio.run(shortcut_adapter.move_item(tool_id, state))
        assert self._story(shortcut_client, tool_id)["workflow_state_id"] == STATE_IDS[state]
        read = asyncio.run(shortcut_adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        assert isinstance(read, BoardItem)
        assert item.column == state
        assert read.column == state

    def test_columns_lists_the_six_states_in_position_order(self, shortcut_adapter: ShortcutAdapter) -> None:
        assert asyncio.run(shortcut_adapter.columns()) == [
            "Backlog",
            "Ready",
            "Planned",
            "Running",
            "In review",
            "Done",
        ]

    def test_a_mapping_naming_a_missing_state_is_reported_by_check_columns(
        self, shortcut_adapter: ShortcutAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            missing = asyncio.run(shortcut_adapter.check_columns(self._blocked_mapping()))
        assert missing == [TicketState.READY]
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert any("ready" in message and "Blocked" in message for message in warnings)

    def test_a_move_to_a_missing_state_is_refused_and_sends_no_put(
        self,
        shortcut_project: ProjectManagementConfig,
        shortcut_client: ShortcutRestClient,
        shortcut_stand_in: ShortcutStandIn,
    ) -> None:
        adapter = ShortcutAdapter(project=shortcut_project, mapping=self._blocked_mapping(), client=shortcut_client)
        tool_id = self._create(adapter)
        with pytest.raises(SEProjectToolColumnError) as raised:
            asyncio.run(adapter.move_item(tool_id, TicketState.READY))
        assert "ready" in str(raised.value)
        assert "Blocked" in str(raised.value)
        assert raised.value.operation == "move_item"
        assert self._puts(shortcut_stand_in) == []

    def test_a_move_the_workflow_forbids_raises_a_transition_error(
        self,
        shortcut_adapter: ShortcutAdapter,
        shortcut_client: ShortcutRestClient,
        shortcut_stand_in: ShortcutStandIn,
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        shortcut_stand_in.forbid("Backlog", "Done")
        with pytest.raises(SEProjectToolTransitionError) as raised:
            asyncio.run(shortcut_adapter.move_item(tool_id, TicketState.DONE))
        assert raised.value.adapter_id == "shortcut"
        assert raised.value.operation == "move_item"
        text = str(raised.value)
        for name in ("Backlog", "Done", "Ready", "Planned", "Running", "In review"):
            assert name in text
        assert self._story(shortcut_client, tool_id)["workflow_state_id"] == STATE_IDS[TicketState.BACKLOG]

    def test_a_move_still_works_after_a_forbidden_one(
        self,
        shortcut_adapter: ShortcutAdapter,
        shortcut_client: ShortcutRestClient,
        shortcut_stand_in: ShortcutStandIn,
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        shortcut_stand_in.forbid("Backlog", "Done")
        with pytest.raises(SEProjectToolTransitionError):
            asyncio.run(shortcut_adapter.move_item(tool_id, TicketState.DONE))
        asyncio.run(shortcut_adapter.move_item(tool_id, TicketState.READY))
        assert self._story(shortcut_client, tool_id)["workflow_state_id"] == STATE_IDS[TicketState.READY]

    def test_an_adapter_with_no_mapping_cannot_move_an_item(
        self, shortcut_project: ProjectManagementConfig, shortcut_client: ShortcutRestClient
    ) -> None:
        adapter = ShortcutAdapter(project=shortcut_project, client=shortcut_client)
        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(adapter.move_item("1000", TicketState.READY))

    def test_closing_an_item_sets_the_done_state_and_keeps_the_owner(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        asyncio.run(shortcut_adapter.assign(tool_id, ToolAccount(id="account-a", display_name="Account A")))
        item = asyncio.run(shortcut_adapter.close_item(tool_id))
        story = self._story(shortcut_client, tool_id)
        assert story["workflow_state_id"] == STATE_IDS[TicketState.DONE]
        assert story["owner_ids"] == ["account-a"]
        read = asyncio.run(shortcut_adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        assert isinstance(read, BoardItem)
        assert item.closed is True
        assert read.closed is True

    def test_closing_with_a_missing_done_column_uses_the_first_done_type_state(
        self,
        shortcut_project: ProjectManagementConfig,
        shortcut_client: ShortcutRestClient,
    ) -> None:
        mapping = ColumnMapping(
            backlog="Backlog",
            ready="Ready",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Finished",
        )
        adapter = ShortcutAdapter(project=shortcut_project, mapping=mapping, client=shortcut_client)
        tool_id = self._create(adapter)
        asyncio.run(adapter.close_item(tool_id))
        assert self._story(shortcut_client, tool_id)["workflow_state_id"] == STATE_IDS[TicketState.DONE]

    def test_no_put_of_a_move_sends_owner_ids(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        for state in ColumnMapping.STATES:
            asyncio.run(shortcut_adapter.move_item(tool_id, state))
        puts = self._puts(shortcut_stand_in)
        assert len(puts) == len(ColumnMapping.STATES)
        for put in puts:
            body = put["body"]
            assert isinstance(body, dict)
            assert "owner_ids" not in body
