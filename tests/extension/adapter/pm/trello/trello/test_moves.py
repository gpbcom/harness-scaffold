from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError, SEProjectToolTransitionError
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloAdapterMoves:
    @pytest.mark.parametrize("state", list(ColumnMapping.STATES))
    def test_a_move_puts_the_card_in_the_list_of_the_mapped_column(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem], state: TicketState
    ) -> None:
        created = new_card()
        assert created.tool_id is not None
        moved = asyncio.run(trello_adapter.move_item(created.tool_id, state))
        assert isinstance(moved, BoardItem)
        assert moved.column == state
        read = asyncio.run(trello_adapter.read_item(created.tool_id))
        assert isinstance(read, BoardItem)
        assert read.column == state

    def test_a_move_keeps_the_members(self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]) -> None:
        created = new_card()
        assert created.tool_id is not None
        account = asyncio.run(trello_adapter.find_account("accounta"))
        assert account is not None
        asyncio.run(trello_adapter.assign(created.tool_id, account))
        moved = asyncio.run(trello_adapter.move_item(created.tool_id, TicketState.RUNNING))
        assert isinstance(moved, BoardItem)
        assert moved.assignee is not None
        assert moved.assignee.id == account.id

    def test_a_missing_list_refuses_the_move_and_creates_no_list(
        self,
        stand_in_with_lists: Callable[..., TrelloStandIn],
        adapter_on: Callable[[TrelloStandIn], TrelloAdapter],
        new_card: Callable[..., BoardItem],
    ) -> None:
        names = [name for name in TrelloStandIn.LISTS if name != "In review"]
        server = stand_in_with_lists(names)
        adapter = adapter_on(server)
        created = new_card(adapter=adapter)
        assert created.tool_id is not None
        with pytest.raises(SEProjectToolColumnError) as raised:
            asyncio.run(adapter.move_item(created.tool_id, TicketState.IN_REVIEW))
        assert "In review" in str(raised.value)
        assert "in-review" in str(raised.value) or "in review" in str(raised.value).lower()
        read = asyncio.run(adapter.read_item(created.tool_id))
        assert isinstance(read, BoardItem)
        assert read.column == TicketState.BACKLOG
        assert server.list_names() == names

    def test_check_columns_names_the_state_whose_list_is_missing(
        self,
        stand_in_with_lists: Callable[..., TrelloStandIn],
        adapter_on: Callable[[TrelloStandIn], TrelloAdapter],
        column_mapping: ColumnMapping,
    ) -> None:
        names = [name for name in TrelloStandIn.LISTS if name != "In review"]
        server = stand_in_with_lists(names)
        assert asyncio.run(adapter_on(server).check_columns(column_mapping)) == [TicketState.IN_REVIEW]
        assert server.list_names() == names

    def test_check_columns_is_empty_when_every_list_exists(
        self, trello_adapter: TrelloAdapter, column_mapping: ColumnMapping
    ) -> None:
        assert asyncio.run(trello_adapter.check_columns(column_mapping)) == []

    def test_a_refused_move_raises_a_transition_error_and_the_card_stays(
        self,
        trello_adapter: TrelloAdapter,
        trello_stand_in: TrelloStandIn,
        new_card: Callable[..., BoardItem],
    ) -> None:
        created = new_card()
        assert created.tool_id is not None
        trello_stand_in.forbid_move("Done")
        with pytest.raises(SEProjectToolTransitionError) as raised:
            asyncio.run(trello_adapter.move_item(created.tool_id, TicketState.DONE))
        assert raised.value.adapter_id == "trello"
        assert raised.value.operation == "move_item"
        assert "Backlog" in str(raised.value)
        assert "Done" in str(raised.value)
        read = asyncio.run(trello_adapter.read_item(created.tool_id))
        assert isinstance(read, BoardItem)
        assert read.column == TicketState.BACKLOG

    def test_a_move_with_no_mapping_raises_a_column_error(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card()
        assert created.tool_id is not None
        unmapped = TrelloAdapter(project=trello_adapter.project, mapping=None, api=trello_adapter.api)
        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(unmapped.move_item(created.tool_id, TicketState.RUNNING))
