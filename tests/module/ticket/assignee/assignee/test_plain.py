from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.module.board.claim.file.file import ClaimFile
from tests.module.ticket.assignee.helpers import assignee, console, printed, write_page
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class TestTicketAssigneePlain:
    @pytest.fixture
    def plain_tool(self) -> StandInTool:
        return StandInTool({"item-98": None, "item-99": None}, accounts=["ana", "ben"], assignable=False)

    def _page(self, root: Path, ticket: str = "T9.98") -> str:
        return (root / "docs" / "tickets" / ticket / "TICKET.md").read_text(encoding="utf-8")

    def test_a_confirmed_claim_is_written_in_the_ticket_page(
        self, root: Path, home: Path, host: StandInHost, plain_tool: StandInTool
    ) -> None:
        result = asyncio.run(assignee(root, home, host, plain_tool, console(["y"])).ensure(["T9.98"]))

        assert result == ["T9.98"]
        assert "**Assignee:** @ana" in self._page(root)
        record = ClaimFile(root).read().of("T9.98")
        assert record is not None
        assert record.person == "ana"

    def test_a_second_ensure_sees_the_line_as_the_persons_and_asks_nothing(
        self, root: Path, home: Path, host: StandInHost, plain_tool: StandInTool
    ) -> None:
        screen = console(["y"])
        asyncio.run(assignee(root, home, host, plain_tool, screen).ensure(["T9.98"]))
        subject = assignee(root, home, host, plain_tool, screen)

        result = asyncio.run(subject.ensure(["T9.98"]))

        assert result == ["T9.98"]
        assert subject.kept == ["T9.98"]
        assert printed(screen).count("Confirm?") == 1

    def test_a_line_of_the_persons_login_in_another_case_is_theirs(
        self, root: Path, home: Path, host: StandInHost, plain_tool: StandInTool
    ) -> None:
        write_page(root, "T9.98", assignee="ANA")
        subject = assignee(root, home, host, plain_tool, console([]))

        assert asyncio.run(subject.ensure(["T9.98"])) == ["T9.98"]
        assert subject.kept == ["T9.98"]

    def test_a_line_of_another_login_leaves_the_ticket_to_them(
        self, root: Path, home: Path, host: StandInHost, plain_tool: StandInTool
    ) -> None:
        write_page(root, "T9.98", assignee="zed")
        before = self._page(root)
        subject = assignee(root, home, host, plain_tool, console(["y"]))

        assert asyncio.run(subject.ensure(["T9.98"])) == []
        assert subject.others == {"T9.98": "zed"}
        assert self._page(root) == before

    def test_a_ticket_with_no_board_item_is_claimed_in_its_page(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        write_page(root, "T9.97")

        result = asyncio.run(assignee(root, home, host, tool, console(["y"])).ensure(["T9.97"]))

        assert result == ["T9.97"]
        assert "**Assignee:** @ana" in self._page(root, "T9.97")
        assert tool.assigns == []

    def test_a_ticket_with_no_page_is_claimed_and_its_line_written_once_the_page_is_there(
        self, root: Path, home: Path, host: StandInHost, plain_tool: StandInTool
    ) -> None:
        screen = console(["y"])
        subject = assignee(root, home, host, plain_tool, screen)

        assert asyncio.run(subject.ensure(["T9.99"])) == ["T9.99"]
        record = ClaimFile(root).read().of("T9.99")
        assert record is not None
        assert record.person == "ana"
        assert not (root / "docs" / "tickets" / "T9.99" / "TICKET.md").exists()

        assert asyncio.run(subject.ensure(["T9.99"])) == ["T9.99"]
        write_page(root, "T9.99")
        subject.write_line("T9.99")

        assert "**Assignee:** @ana" in self._page(root, "T9.99")
        assert printed(screen).count("Confirm?") == 1

    def test_a_later_run_of_the_flow_keeps_the_recorded_claim_and_writes_its_line(
        self, root: Path, home: Path, host: StandInHost, plain_tool: StandInTool
    ) -> None:
        asyncio.run(assignee(root, home, host, plain_tool, console(["y"])).ensure(["T9.99"]))
        write_page(root, "T9.99")
        subject = assignee(root, home, host, plain_tool, console([]))

        assert asyncio.run(subject.ensure(["T9.99"])) == ["T9.99"]
        subject.write_line("T9.99")

        assert subject.kept == ["T9.99"]
        assert "**Assignee:** @ana" in self._page(root, "T9.99")
