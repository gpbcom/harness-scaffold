from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloAdapterAssignees:
    ACCOUNT_A = ToolAccount(id="account-a", display_name="Account A", handle="accounta")
    ACCOUNT_B = ToolAccount(id="account-b", display_name="Account B", handle="accountb")

    @pytest.fixture
    def card_id(self, trello_adapter: TrelloAdapter) -> str:
        created = asyncio.run(
            trello_adapter.create_item(BoardItemKind.TICKET, "T9.01", "T9.01 A ticket", "Body.", [], None)
        )
        assert isinstance(created, BoardItem)
        assert created.tool_id is not None
        return created.tool_id

    def _read(self, adapter_under_test: TrelloAdapter, card_id: str) -> BoardItem:
        item = asyncio.run(adapter_under_test.read_item(card_id))
        assert isinstance(item, BoardItem)
        return item

    def test_a_known_handle_gives_its_account(self, trello_adapter: TrelloAdapter) -> None:
        assert asyncio.run(trello_adapter.find_account("accounta")) == self.ACCOUNT_A

    def test_an_unknown_handle_gives_none_and_a_warning_naming_it(
        self, trello_adapter: TrelloAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING, logger="hscaffold"):
            found: Optional[ToolAccount] = asyncio.run(trello_adapter.find_account("nobody-here"))
        assert found is None
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert any("nobody-here" in record.getMessage() for record in warnings)

    def test_assigning_sets_the_member_and_the_item_reads_it_back(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn, card_id: str
    ) -> None:
        returned = asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_A))
        assert isinstance(returned, BoardItem)
        expected = ToolAccount(id="account-a", display_name="Account A", handle=None)
        assert returned.assignee == expected
        assert self._read(trello_adapter, card_id).assignee == expected
        assert trello_stand_in.card(card_id)["idMembers"] == ["account-a"]

    def test_assigning_the_same_account_again_makes_no_write(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn, card_id: str
    ) -> None:
        asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_A))
        before_read = len(trello_stand_in.calls)
        self._read(trello_adapter, card_id)
        read_cost = len(trello_stand_in.calls) - before_read
        calls_before = list(trello_stand_in.calls)
        returned = asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_A))
        new_calls = trello_stand_in.calls[len(calls_before) :]
        assert isinstance(returned, BoardItem)
        assert returned.assignee is not None
        assert returned.assignee.id == "account-a"
        assert len(new_calls) == read_cost
        assert all(method == "GET" for method, _ in new_calls)

    def test_a_second_account_is_refused_naming_the_holder(self, trello_adapter: TrelloAdapter, card_id: str) -> None:
        asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_A))
        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_B))
        text = str(raised.value)
        assert "Account A" in text or "account-a" in text
        assert self._read(trello_adapter, card_id).assignee == ToolAccount(
            id="account-a", display_name="Account A", handle=None
        )

    def test_the_assignee_survives_a_move_and_a_close(self, trello_adapter: TrelloAdapter, card_id: str) -> None:
        asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_A))
        moved = asyncio.run(trello_adapter.move_item(card_id, TicketState.READY))
        assert isinstance(moved, BoardItem)
        assert moved.assignee is not None
        assert moved.assignee.id == "account-a"
        closed = asyncio.run(trello_adapter.close_item(card_id))
        assert isinstance(closed, BoardItem)
        assert closed.closed is True
        assert closed.assignee is not None
        assert closed.assignee.id == "account-a"

    def test_unassigning_removes_the_assignee(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn, card_id: str
    ) -> None:
        asyncio.run(trello_adapter.assign(card_id, self.ACCOUNT_A))
        assert asyncio.run(trello_adapter.unassign(card_id)) is None
        assert self._read(trello_adapter, card_id).assignee is None
        assert trello_stand_in.card(card_id)["idMembers"] == []

    def test_a_member_the_board_lacks_is_refused(self, trello_adapter: TrelloAdapter, card_id: str) -> None:
        stranger = ToolAccount(id="account-z", display_name="Account Z", handle="accountz")
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(trello_adapter.assign(card_id, stranger))
        assert self._read(trello_adapter, card_id).assignee is None
