from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.board.claim.claim import TicketClaim
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.assignee.exception import (
    SETicketAssigneeDeclined,
    SETicketAssigneeUnattended,
    SETicketAssigneeUnverified,
)
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.e2e.parity.start.conftest import RoadmapFactory, RowReader
from tests.module.ticket.assignee.helpers import assignee as a_claim
from tests.module.ticket.assignee.helpers import console, printed, write_board, write_page
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.lookup.stand_in_lookup import StandInLookup
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool
from tests.module.ticket.group.planning.helpers import write_plan
from tests.module.ticket.plan.planning.helpers import adapter, an_answer, prompts, valid_tasks
from tests.module.ticket.run.helpers import a_config, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestAssigneeParity:
    def _tool(self, items: Optional[Dict[str, Optional[str]]] = None, assignable: bool = False) -> StandInTool:
        return StandInTool(items or {}, accounts=["ana", "ben"], assignable=assignable)

    def _planning(self, root: Path, home: Path, screen: TerminalConsole, login: str = "ana") -> TicketGroupPlanning:
        claim = a_claim(root, home, StandInHost(login), self._tool(), screen)
        worker = adapter(root, "log", [an_answer(valid_tasks())])
        return TicketGroupPlanning(root, console=screen, adapter=worker, assignee=claim)

    def _claimed_by(self, root: Path) -> List[str]:
        return [f"{record.ticket}:{record.person}" for record in ClaimFile(root).read().claims]

    def test_a_ticket_is_claimed_for_the_verified_account_before_it_is_planned(
        self, tmp_path: Path, team_project: RoadmapFactory
    ) -> None:
        """Proves the parity row of ``TKT-36``."""
        root = team_project({"T1.01": []})
        git(root, "config", "user.name", "ben")
        git(root, "config", "user.email", "ben@example.com")
        screen = console(["y"])
        flow = self._planning(root, tmp_path / "home", screen)
        assert asyncio.run(flow.plan(["T1.01"])) == ExitCode.SUCCESS
        assert "T1.01 will be assigned to you (@ana)" in printed(screen)
        assert self._claimed_by(root) == ["T1.01:ana"]
        page = root / "docs" / "tickets" / "T1.01" / "TICKET.md"
        assert "**Assignee:** @ana" in page.read_text(encoding="utf-8")

    @pytest.mark.parametrize(
        ("login", "answers", "interactive", "error"),
        [
            ("zed", ["y"], True, SETicketAssigneeUnverified),
            ("ana", ["n"], True, SETicketAssigneeDeclined),
            ("ana", [], False, SETicketAssigneeUnattended),
        ],
        ids=["unverified", "declined", "unattended"],
    )
    def test_nothing_is_planned_without_a_verified_and_confirmed_assignee(
        self,
        tmp_path: Path,
        team_project: RoadmapFactory,
        login: str,
        answers: List[str],
        interactive: bool,
        error: Type[Exception],
    ) -> None:
        """Proves the parity rows of ``TKT-36`` and ``tickets-claim``."""
        root = team_project({"T1.01": []})
        flow = self._planning(root, tmp_path / "home", console(answers, interactive), login)
        with pytest.raises(error):
            asyncio.run(flow.plan(["T1.01"]))
        assert self._claimed_by(root) == []
        assert prompts(root, "log", "planner") == []

    def test_a_run_leaves_the_ticket_of_someone_else_to_them(
        self, tmp_path: Path, team_project: RoadmapFactory
    ) -> None:
        """Proves the parity row of ``TKT-36``."""
        root = team_project({"T1.01": []})
        write_plan(root, "T1.01", approved=True)
        write_page(root, "T1.01", "ben")
        claim = a_claim(root, tmp_path / "home", StandInHost("ana"), self._tool(), console(["y"]))
        worker = StandInWorkerAdapter(tmp_path / "stand-in", root, [])
        run = TicketGroupRun(root, ["T1.01"], console=console([]), adapter=worker, limit=a_limit(), assignee=claim)
        asyncio.run(run.execute())
        assert claim.others == {"T1.01": "ben"}
        assert run.held == {"T1.01": [StartAssignee.REASON.format(ticket="T1.01")]}
        assert run.started == []
        assert worker.runs() == []
        assert self._claimed_by(root) == []

    def test_force_never_starts_the_ticket_of_someone_else(
        self, team_project: RoadmapFactory, ticket_row: RowReader
    ) -> None:
        """Proves the parity row of ``TKT-36``."""
        root = team_project({"T1.01": []})
        write_plan(root, "T1.01", approved=True)
        rule = StartRule(root, a_config(["python"]), limit=a_limit(), assignee=StartAssignee([]))
        row = ticket_row(root, "T1.01")
        verdict = asyncio.run(rule.judge(row, ["T1.01"], set()))
        assert verdict.state is StartState.HELD
        assert asyncio.run(rule.force(row, verdict)) == [StartAssignee.REASON.format(ticket="T1.01")]

    @pytest.mark.parametrize(
        ("holder", "code", "after"),
        [(None, ExitCode.SUCCESS, "ana"), ("ben", ExitCode.FAILURE, "ben")],
        ids=["free", "held-by-another"],
    )
    def test_claiming_a_ticket_assigns_a_free_one_and_leaves_a_held_one(
        self,
        tmp_path: Path,
        team_project: RoadmapFactory,
        holder: Optional[str],
        code: ExitCode,
        after: str,
    ) -> None:
        """Proves the parity rows of ``TKT-36`` and ``tickets-claim``."""
        root = team_project({"T1.01": []})
        write_board(root, {"T1.01": "1"})
        tool = self._tool({"1": holder}, assignable=True)
        claim = TicketClaim(
            root,
            home=tmp_path / "home",
            lookup=StandInLookup(StandInHost("ana"), tool),
            console=console([]),
        )
        assert asyncio.run(claim.take(["T1.01"])) == code
        assert tool.items["1"] == after
        assert self._claimed_by(root) == (["T1.01:ana"] if holder is None else [])
