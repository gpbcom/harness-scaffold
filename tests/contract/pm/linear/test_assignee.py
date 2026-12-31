from __future__ import annotations

# Standard library imports
import asyncio
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.linear.linear import LinearAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.linear.fake.server import LinearStandIn


class TestLinearAssignee:
    ALICE_ID = "user-alice"
    ALICE_NAME = "Alice Martin"

    def _create(self, linear_adapter: LinearAdapter) -> str:
        item = asyncio.run(linear_adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def _assignee_id(self, linear_adapter: LinearAdapter, tool_id: str) -> str:
        item = asyncio.run(linear_adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        assert item.assignee is not None
        assert item.assignee.id is not None
        return item.assignee.id

    def _update_count(self, linear_stand_in: LinearStandIn) -> int:
        return len([body for body in linear_stand_in.requests if body.get("operationName") == "IssueUpdate"])

    def _alice(self, linear_adapter: LinearAdapter) -> ToolAccount:
        account = asyncio.run(linear_adapter.find_account("alice"))
        assert account is not None
        return account

    def test_an_account_on_the_second_page_of_users_is_found(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn
    ) -> None:
        linear_stand_in.workspace.users.extend(
            {
                "id": f"user-{number}",
                "name": f"Person {number}",
                "displayName": f"person{number}",
                "email": f"p{number}@example.com",
                "active": True,
            }
            for number in range(100)
        )
        linear_stand_in.workspace.users.append(
            {
                "id": "user-late",
                "name": "Late Comer",
                "displayName": "late",
                "email": "late@example.com",
                "active": True,
            }
        )

        account = asyncio.run(linear_adapter.find_account("late"))

        assert account == ToolAccount(id="user-late", display_name="Late Comer", handle="late")

    @pytest.mark.parametrize("handle", ["alice", "ALICE", "alice.martin@example.com", "alice.martin"])
    def test_an_account_is_found_by_display_name_email_or_email_local_part(
        self, linear_adapter: LinearAdapter, handle: str
    ) -> None:
        account = asyncio.run(linear_adapter.find_account(handle))

        assert account == ToolAccount(id=self.ALICE_ID, display_name=self.ALICE_NAME, handle=handle)

    def test_an_unknown_handle_gives_none_and_a_warning_naming_it(
        self, linear_adapter: LinearAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level("WARNING"):
            account = asyncio.run(linear_adapter.find_account("nobody"))

        assert account is None
        warnings = [record.getMessage() for record in caplog.records if record.levelname == "WARNING"]
        assert any("nobody" in message for message in warnings)

    def test_assigning_an_account_sets_the_assignee(self, linear_adapter: LinearAdapter) -> None:
        tool_id = self._create(linear_adapter)

        asyncio.run(linear_adapter.assign(tool_id, self._alice(linear_adapter)))

        assert self._assignee_id(linear_adapter, tool_id) == self.ALICE_ID

    def test_assigning_the_same_account_again_sends_no_update(
        self, linear_adapter: LinearAdapter, linear_stand_in: LinearStandIn
    ) -> None:
        tool_id = self._create(linear_adapter)
        account = self._alice(linear_adapter)
        asyncio.run(linear_adapter.assign(tool_id, account))
        before = self._update_count(linear_stand_in)

        asyncio.run(linear_adapter.assign(tool_id, account))

        assert self._update_count(linear_stand_in) == before
        assert self._assignee_id(linear_adapter, tool_id) == self.ALICE_ID

    def test_assigning_another_account_is_refused_naming_the_holder(self, linear_adapter: LinearAdapter) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.assign(tool_id, self._alice(linear_adapter)))

        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(linear_adapter.assign(tool_id, ToolAccount(id="account-b", display_name="Account B")))

        assert raised.value.operation == "assign"
        assert self.ALICE_NAME in str(raised.value) or self.ALICE_ID in str(raised.value)
        assert self._assignee_id(linear_adapter, tool_id) == self.ALICE_ID

    @pytest.mark.parametrize("state", list(TicketState))
    def test_the_assignee_survives_a_move_to_every_state(
        self, linear_adapter: LinearAdapter, state: TicketState
    ) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.assign(tool_id, self._alice(linear_adapter)))

        asyncio.run(linear_adapter.move_item(tool_id, state))

        assert self._assignee_id(linear_adapter, tool_id) == self.ALICE_ID

    def test_the_assignee_survives_an_update(self, linear_adapter: LinearAdapter) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.assign(tool_id, self._alice(linear_adapter)))
        labels: List[str] = ["phase"]

        asyncio.run(linear_adapter.update_item(tool_id, "T9.01 A new title", "A new body", labels))

        assert self._assignee_id(linear_adapter, tool_id) == self.ALICE_ID

    def test_the_assignee_survives_closing_the_item(self, linear_adapter: LinearAdapter) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.assign(tool_id, self._alice(linear_adapter)))

        asyncio.run(linear_adapter.close_item(tool_id))

        assert self._assignee_id(linear_adapter, tool_id) == self.ALICE_ID

    def test_unassigning_removes_the_assignee(self, linear_adapter: LinearAdapter) -> None:
        tool_id = self._create(linear_adapter)
        asyncio.run(linear_adapter.assign(tool_id, self._alice(linear_adapter)))

        asyncio.run(linear_adapter.unassign(tool_id))

        item = asyncio.run(linear_adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        assert item.assignee is None
