from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.gitlab.fake.server import GitLabStandIn


class TestGitLabAssignee:
    ISSUES = "/projects/acme/tools/demo/issues/"

    def _create(self, adapter: GitLabIssueAdapter) -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T4.11", "T4.11 GitLab", "Body.", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def _alice(self, adapter: GitLabIssueAdapter) -> ToolAccount:
        account = asyncio.run(adapter.find_account("alice"))
        assert account is not None
        return account

    def _read(self, adapter: GitLabIssueAdapter, tool_id: str) -> BoardItem:
        item = asyncio.run(adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        return item

    def _puts(self, stand_in: GitLabStandIn, tool_id: str) -> List[Dict[str, JsonValue]]:
        return stand_in.bodies("PUT", self.ISSUES + tool_id)

    @pytest.mark.parametrize("handle", ["alice", "@alice", "ALICE", "@Alice"], ids=["plain", "at", "case", "both"])
    def test_an_active_user_is_found_by_username_in_any_form(
        self, gitlab_adapter: GitLabIssueAdapter, handle: str
    ) -> None:
        account = asyncio.run(gitlab_adapter.find_account(handle))

        assert account is not None
        assert account.id == "alice"
        assert account.display_name == "Alice Martin"
        assert account.handle is not None

    @pytest.mark.parametrize("handle", ["gone", "nobody"], ids=["blocked", "unknown"])
    def test_a_blocked_or_unknown_user_gives_none_and_a_warning(
        self, gitlab_adapter: GitLabIssueAdapter, caplog: pytest.LogCaptureFixture, handle: str
    ) -> None:
        with caplog.at_level(logging.WARNING):
            account = asyncio.run(gitlab_adapter.find_account(handle))

        assert account is None
        assert any(record.levelno == logging.WARNING and handle in record.getMessage() for record in caplog.records)

    def test_assigning_sets_the_assignee_and_the_item_reads_back_with_the_name(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        tool_id = self._create(gitlab_adapter)

        asyncio.run(gitlab_adapter.assign(tool_id, self._alice(gitlab_adapter)))

        assert "assignee_ids" in self._puts(gitlab_stand_in, tool_id)[-1]
        assignee = self._read(gitlab_adapter, tool_id).assignee
        assert assignee is not None
        assert (assignee.id, assignee.display_name) == ("alice", "Alice Martin")

    def test_assigning_the_same_account_again_sends_no_write(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        tool_id = self._create(gitlab_adapter)
        account = self._alice(gitlab_adapter)
        asyncio.run(gitlab_adapter.assign(tool_id, account))
        puts = len(self._puts(gitlab_stand_in, tool_id))

        item = asyncio.run(gitlab_adapter.assign(tool_id, account))

        assert isinstance(item, BoardItem)
        assert len(self._puts(gitlab_stand_in, tool_id)) == puts

    def test_another_account_cannot_take_a_claimed_item_and_the_error_names_the_holder(
        self, gitlab_adapter: GitLabIssueAdapter
    ) -> None:
        tool_id = self._create(gitlab_adapter)
        asyncio.run(gitlab_adapter.assign(tool_id, self._alice(gitlab_adapter)))

        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(gitlab_adapter.assign(tool_id, ToolAccount(id="account-a", display_name="Account A")))

        assert "Alice Martin" in str(raised.value)
        assert "alice" in str(raised.value)

    def test_an_unknown_account_is_refused(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        tool_id = self._create(gitlab_adapter)

        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(gitlab_adapter.assign(tool_id, ToolAccount(id="nobody", display_name="Nobody")))

    @pytest.mark.parametrize("operation", ["update", "move", "close"])
    def test_the_assignee_survives_and_no_write_holds_assignee_ids(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn, operation: str
    ) -> None:
        tool_id = self._create(gitlab_adapter)
        asyncio.run(gitlab_adapter.assign(tool_id, self._alice(gitlab_adapter)))
        assigned_puts = len(self._puts(gitlab_stand_in, tool_id))

        if operation == "update":
            asyncio.run(gitlab_adapter.update_item(tool_id, "T4.11 Renamed", "New body.", ["kept"]))
        elif operation == "move":
            asyncio.run(gitlab_adapter.move_item(tool_id, TicketState.RUNNING))
        else:
            asyncio.run(gitlab_adapter.close_item(tool_id))

        assignee = self._read(gitlab_adapter, tool_id).assignee
        assert assignee is not None
        assert assignee.id == "alice"
        later = self._puts(gitlab_stand_in, tool_id)[assigned_puts:]
        assert later
        assert all("assignee_ids" not in body for body in later)

    def test_unassigning_sends_zero_and_another_account_can_then_claim(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        tool_id = self._create(gitlab_adapter)
        asyncio.run(gitlab_adapter.assign(tool_id, self._alice(gitlab_adapter)))

        assert asyncio.run(gitlab_adapter.unassign(tool_id)) is None

        assert self._puts(gitlab_stand_in, tool_id)[-1]["assignee_ids"] == [0]
        assert self._read(gitlab_adapter, tool_id).assignee is None
        other = asyncio.run(gitlab_adapter.find_account("account-a"))
        assert other is not None
        asyncio.run(gitlab_adapter.assign(tool_id, other))
        assignee = self._read(gitlab_adapter, tool_id).assignee
        assert assignee is not None
        assert assignee.id == "account-a"
