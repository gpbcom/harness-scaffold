from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolClaimedError,
    SEProjectToolError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.claim.exception import (
    SEClaimAccountMissing,
    SEClaimItemMissing,
    SEClaimNoAssignee,
    SEClaimRaced,
    SEClaimToolUnreachable,
)
from hscaffold.module.board.claim.item.item import ClaimItem


def an_item(tool_id: str = "42") -> BoardItem:
    return BoardItem(roadmap_id="T6.09", kind=BoardItemKind.TICKET, title="Claim", tool_id=tool_id)


def an_account(account_id: str) -> ToolAccount:
    return ToolAccount(id=account_id, display_name=f"Name of {account_id}", handle=account_id)


def a_person(pm_account: Optional[str] = None, git_account: str = "ana-martin") -> TeamPerson:
    return TeamPerson.model_validate(
        {"id": "ana", "name": "Ana Martin", "git-account": git_account, "pm-account": pm_account, "roles": ["lead"]}
    )


def a_degradation() -> Degradation:
    return Degradation(adapter="stand-in", operation="assign", reason="No assignees.", instead="Assign by hand.")


class TestClaimItem:
    @pytest.fixture
    def board(self, tmp_path: Path) -> BoardFile:
        board_file = BoardFile(tmp_path)
        board_file.write(
            BoardRegister(
                url="https://example.test/project/1",
                items=[
                    BoardRecord(roadmap_id="T6.09", kind=BoardItemKind.TICKET, title="Claim", tool_id="42"),
                ],
            )
        )
        return board_file

    def _add_item(self, tool: ProjectToolAdapter, item: BoardItem) -> None:
        tool.add_item(item)  # type: ignore[attr-defined]

    def _add_account(self, tool: ProjectToolAdapter, account: ToolAccount) -> None:
        tool.add_account(account)  # type: ignore[attr-defined]

    def _calls(self, tool: ProjectToolAdapter) -> List[str]:
        calls: List[str] = tool.calls  # type: ignore[attr-defined]
        return calls

    def _no_assignee(self, tool: ProjectToolAdapter) -> None:
        tool.no_assignee = True  # type: ignore[attr-defined]

    def _fail_with(self, tool: ProjectToolAdapter, error: SEProjectToolError) -> None:
        tool.fail_with(error)  # type: ignore[attr-defined]

    def _race_with(self, tool: ProjectToolAdapter, account: ToolAccount) -> None:
        tool.race_with(account)  # type: ignore[attr-defined]

    def test_read_finds_the_tool_id_in_the_board_file_and_reads_through_the_tool(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_item(stand_in_tool, an_item("42"))
        assert asyncio.run(ClaimItem(stand_in_tool, board).read("T6.09")).tool_id == "42"

    @pytest.mark.parametrize("ticket_id", ["T6.99", "T6.10"])
    def test_read_without_a_record_is_refused(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile, ticket_id: str
    ) -> None:
        with pytest.raises(SEClaimItemMissing):
            asyncio.run(ClaimItem(stand_in_tool, board).read(ticket_id))

    def test_read_of_a_degradation_has_no_assignee(self, stand_in_tool: ProjectToolAdapter, board: BoardFile) -> None:
        self._no_assignee(stand_in_tool)
        self._add_item(stand_in_tool, an_item())
        with pytest.raises(SEClaimNoAssignee):
            asyncio.run(ClaimItem(stand_in_tool, board).read("T6.09"))

    def test_read_of_a_tool_error_is_unreachable_and_keeps_the_cause(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        cause = SEProjectToolUnreachableError("stand-in", "read_item", "Down.", "Retry.")
        self._fail_with(stand_in_tool, cause)
        with pytest.raises(SEClaimToolUnreachable) as caught:
            asyncio.run(ClaimItem(stand_in_tool, board).read("T6.09"))
        assert caught.value.__cause__ is cause

    def test_the_account_of_a_person_is_looked_up_by_the_tool_account_first(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_account(stand_in_tool, an_account("ana-tool"))
        self._add_account(stand_in_tool, an_account("ana-martin"))
        account = asyncio.run(ClaimItem(stand_in_tool, board).account_of(a_person(pm_account="ana-tool")))
        assert account.id == "ana-tool"

    def test_the_account_of_a_person_falls_back_to_the_git_account(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_account(stand_in_tool, an_account("ana-martin"))
        assert asyncio.run(ClaimItem(stand_in_tool, board).account_of(a_person())).id == "ana-martin"

    def test_a_person_without_an_account_is_refused_by_id(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        with pytest.raises(SEClaimAccountMissing) as caught:
            asyncio.run(ClaimItem(stand_in_tool, board).account_of(a_person()))
        assert "ana" in f"{caught.value.cause} {caught.value.action}"

    def test_assign_writes_then_reads_back_and_returns_the_item_assigned(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_item(stand_in_tool, an_item())
        account = an_account("ana-martin")
        item = asyncio.run(ClaimItem(stand_in_tool, board).assign(an_item(), account))
        assert item.assignee == account
        assert self._calls(stand_in_tool)[-1] != "unassign 42"
        assert "assign 42 ana-martin" in self._calls(stand_in_tool)

    def test_a_different_account_on_the_read_back_is_a_race(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_item(stand_in_tool, an_item())
        self._race_with(stand_in_tool, an_account("bob-stone"))
        with pytest.raises(SEClaimRaced):
            asyncio.run(ClaimItem(stand_in_tool, board).assign(an_item(), an_account("ana-martin")))

    def test_an_item_claimed_by_another_account_passes_through_unchanged(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_item(stand_in_tool, an_item().model_copy(update={"assignee": an_account("bob-stone")}))
        with pytest.raises(SEProjectToolClaimedError):
            asyncio.run(ClaimItem(stand_in_tool, board).assign(an_item(), an_account("ana-martin")))

    def test_assign_of_a_degradation_has_no_assignee(self, stand_in_tool: ProjectToolAdapter, board: BoardFile) -> None:
        self._no_assignee(stand_in_tool)
        with pytest.raises(SEClaimNoAssignee):
            asyncio.run(ClaimItem(stand_in_tool, board).assign(an_item(), an_account("ana-martin")))

    def test_assign_of_another_tool_error_is_unreachable(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._add_item(stand_in_tool, an_item())
        self._fail_with(stand_in_tool, SEProjectToolUnreachableError("stand-in", "assign", "Down.", "Retry."))
        with pytest.raises(SEClaimToolUnreachable):
            asyncio.run(ClaimItem(stand_in_tool, board).assign(an_item(), an_account("ana-martin")))

    def test_unassign_writes_through_the_tool(self, stand_in_tool: ProjectToolAdapter, board: BoardFile) -> None:
        self._add_item(stand_in_tool, an_item())
        asyncio.run(ClaimItem(stand_in_tool, board).unassign(an_item()))
        assert self._calls(stand_in_tool) == ["unassign 42"]

    def test_unassign_of_a_degradation_has_no_assignee(
        self, stand_in_tool: ProjectToolAdapter, board: BoardFile
    ) -> None:
        self._no_assignee(stand_in_tool)
        with pytest.raises(SEClaimNoAssignee):
            asyncio.run(ClaimItem(stand_in_tool, board).unassign(an_item()))

    def test_unassign_of_a_tool_error_is_unreachable(self, stand_in_tool: ProjectToolAdapter, board: BoardFile) -> None:
        self._add_item(stand_in_tool, an_item())
        self._fail_with(stand_in_tool, SEProjectToolUnreachableError("stand-in", "unassign", "Down.", "Retry."))
        with pytest.raises(SEClaimToolUnreachable):
            asyncio.run(ClaimItem(stand_in_tool, board).unassign(an_item()))
