from __future__ import annotations

import asyncio
import logging
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.shortcut.fake.server import ShortcutStandIn


class TestShortcutAssignee:
    ALICE_ID = "member-alice"
    ALICE_NAME = "Alice Martin"

    def _create(self, adapter: ShortcutAdapter) -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T4.15", "T4.15 Shortcut", "Body.", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def _alice(self, adapter: ShortcutAdapter) -> ToolAccount:
        account = asyncio.run(adapter.find_account("alice"))
        assert account is not None
        return account

    def _read(self, adapter: ShortcutAdapter, tool_id: str) -> BoardItem:
        item = asyncio.run(adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        return item

    def _puts(self, stand_in: ShortcutStandIn, tool_id: str) -> List[Dict[str, JsonValue]]:
        return [
            request
            for request in stand_in.requests
            if request["method"] == "PUT" and request["path"] == f"/stories/{tool_id}"
        ]

    @pytest.mark.parametrize(
        "handle",
        ["alice", "alice.martin@example.com", "alice.martin", "ALICE"],
        ids=["mention", "email", "local", "case"],
    )
    def test_an_active_member_is_found_by_any_of_its_handles(
        self, shortcut_adapter: ShortcutAdapter, handle: str
    ) -> None:
        account = asyncio.run(shortcut_adapter.find_account(handle))

        assert account == ToolAccount(id=self.ALICE_ID, display_name=self.ALICE_NAME, handle=handle)

    @pytest.mark.parametrize("handle", ["gone", "nobody"], ids=["disabled", "unknown"])
    def test_a_disabled_or_unknown_member_gives_none_and_a_warning(
        self, shortcut_adapter: ShortcutAdapter, caplog: pytest.LogCaptureFixture, handle: str
    ) -> None:
        with caplog.at_level(logging.WARNING):
            account = asyncio.run(shortcut_adapter.find_account(handle))

        assert account is None
        assert any(record.levelno == logging.WARNING and handle in record.getMessage() for record in caplog.records)

    def test_assigning_sets_the_owner_and_the_item_reads_back_with_the_name(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        tool_id = self._create(shortcut_adapter)

        asyncio.run(shortcut_adapter.assign(tool_id, self._alice(shortcut_adapter)))

        assert self._puts(shortcut_stand_in, tool_id)[-1]["body"] == {"owner_ids": [self.ALICE_ID]}
        assignee = self._read(shortcut_adapter, tool_id).assignee
        assert assignee is not None
        assert (assignee.id, assignee.display_name) == (self.ALICE_ID, self.ALICE_NAME)

    def test_assigning_the_same_account_again_sends_no_put(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        account = self._alice(shortcut_adapter)
        asyncio.run(shortcut_adapter.assign(tool_id, account))
        puts = len(self._puts(shortcut_stand_in, tool_id))

        item = asyncio.run(shortcut_adapter.assign(tool_id, account))

        assert isinstance(item, BoardItem)
        assert len(self._puts(shortcut_stand_in, tool_id)) == puts

    def test_another_account_cannot_take_a_claimed_item(self, shortcut_adapter: ShortcutAdapter) -> None:
        tool_id = self._create(shortcut_adapter)
        asyncio.run(shortcut_adapter.assign(tool_id, self._alice(shortcut_adapter)))

        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(shortcut_adapter.assign(tool_id, ToolAccount(id="account-a", display_name="Account A")))

        assert raised.value.operation == "assign"
        assert self.ALICE_NAME in str(raised.value)
        assert self.ALICE_ID in str(raised.value)

    def test_unassigning_empties_the_owners_and_frees_the_item(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        asyncio.run(shortcut_adapter.assign(tool_id, self._alice(shortcut_adapter)))

        asyncio.run(shortcut_adapter.unassign(tool_id))

        assert self._puts(shortcut_stand_in, tool_id)[-1]["body"] == {"owner_ids": []}
        assert self._read(shortcut_adapter, tool_id).assignee is None
        account = ToolAccount(id="account-a", display_name="Account A")
        asyncio.run(shortcut_adapter.assign(tool_id, account))
        assignee = self._read(shortcut_adapter, tool_id).assignee
        assert assignee is not None
        assert assignee.id == "account-a"

    @pytest.mark.parametrize("operation", ["update", "move", "close"])
    def test_the_assignee_survives_and_no_put_body_holds_owner_ids(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn, operation: str
    ) -> None:
        tool_id = self._create(shortcut_adapter)
        asyncio.run(shortcut_adapter.assign(tool_id, self._alice(shortcut_adapter)))
        assigned_puts = len(self._puts(shortcut_stand_in, tool_id))

        if operation == "update":
            asyncio.run(shortcut_adapter.update_item(tool_id, "T4.15 Renamed", "New body.", ["kept"]))
        elif operation == "move":
            asyncio.run(shortcut_adapter.move_item(tool_id, TicketState.RUNNING))
        else:
            asyncio.run(shortcut_adapter.close_item(tool_id))

        assignee = self._read(shortcut_adapter, tool_id).assignee
        assert assignee is not None
        assert assignee.id == self.ALICE_ID
        later = self._puts(shortcut_stand_in, tool_id)[assigned_puts:]
        assert later
        assert all(isinstance(request["body"], dict) and "owner_ids" not in request["body"] for request in later)
