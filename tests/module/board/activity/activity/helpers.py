from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, Coroutine, Dict, List, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.board.activity.activity import TeamActivityView
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.view.view import BoardView
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.board.view.advice.stand_in_rule import StandInRule
from tests.module.board.view.view.helpers import BoardViewProject
from tests.module.board.view.view.stand_in_host import PullRequestHost
from tests.module.board.view.view.stand_in_tool import ListingTool


class TeamProject(BoardViewProject):
    """A project of a team of three: claims, plans awaiting an approval, a board cache, a tool and a host.

    ana holds T1.01 (running, with a worktree), T1.02 (in review, pull request 212, push awaiting) and T1.03
    (plan awaiting). ben holds T1.04, idle. chi holds nothing. T2.01 and T2.02 are Ready and unclaimed, and the
    stand-in rule lets only T2.01 start.
    """

    NOW: ClassVar[datetime] = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
    TEAM_YAML: ClassVar[str] = (
        "team:\n"
        "  people:\n"
        "  - {id: ana, name: Ana Martin, git-account: ana-martin, roles: [lead, developer]}\n"
        "  - {id: ben, name: Ben Roux, git-account: ben-roux, roles: [developer]}\n"
        "  - {id: chi, name: Chi Okafor, git-account: chi-okafor, roles: [release-manager, reviewer]}\n"
        "  roles:\n"
        "  - name: lead\n"
        "  - name: developer\n"
        "  - name: reviewer\n"
        "  - name: release-manager\n"
        "  approvers:\n"
        "    plan: [lead]\n"
        "    push: [lead, reviewer]\n"
        "    release: [release-manager]\n"
    )
    COLUMNS: ClassVar[Dict[str, TicketState]] = {
        "T1.01": TicketState.RUNNING,
        "T1.02": TicketState.IN_REVIEW,
        "T1.03": TicketState.PLANNED,
        "T1.04": TicketState.RUNNING,
        "T2.01": TicketState.READY,
        "T2.02": TicketState.READY,
    }

    def __init__(
        self,
        folder: Path,
        tool: str = "github-projects",
        host: str = "github",
        team: bool = True,
        cached: bool = True,
    ) -> None:
        super().__init__(folder, tool=tool, host=host)
        self.tool = ListingTool()
        self.host = PullRequestHost(self.root)
        if team:
            path = self.root / "harness.yaml"
            path.write_text(path.read_text(encoding="utf-8") + self.TEAM_YAML, encoding="utf-8")
        self.awaiting_plan("T1.03")
        self.awaiting_push("T1.02")
        self.commit("Team and plans")
        self.worktree("feature/T1.01", "T1.01-tree")
        self.git("branch", "feature/T1.02")
        self.host.add_pull_request("feature/T1.02", 212)
        if cached:
            self.cache(self.COLUMNS, age_s=120)
        self.claims(self.standard_claims())

    ############################
    # Publicly Exposed Methods #
    ############################

    def awaiting_plan(self, ticket: str) -> None:
        plan = TicketPlanFile(self.root / "docs" / "tickets" / ticket)
        plan.folder.mkdir(parents=True, exist_ok=True)
        plan.path.write_text(f"{plan.awaiting_line()}\n", encoding="utf-8")

    def awaiting_push(self, ticket: str) -> None:
        plan = TicketPlanFile(self.root / "docs" / "tickets" / ticket)
        plan.folder.mkdir(parents=True, exist_ok=True)
        plan.path.write_text(f"{plan.approved_line()}\n{plan.push_awaiting_line()}\n", encoding="utf-8")

    def record(self, ticket: str, person: str, age: timedelta) -> ClaimRecord:
        moment = self.NOW - age
        return ClaimRecord(
            ticket=ticket, person=person, verified=ClaimVerification.STATED, claimed_at=moment, last_activity_at=moment
        )

    def standard_claims(self) -> List[ClaimRecord]:
        return [
            self.record("T1.01", "ana", timedelta(days=2)),
            self.record("T1.02", "ana", timedelta(days=1)),
            self.record("T1.03", "ana", timedelta(hours=1)),
            self.record("T1.04", "ben", timedelta(days=6)),
        ]

    def claims(self, records: List[ClaimRecord]) -> None:
        ClaimFile(self.root).write(ClaimRegister(claims=records))

    def claims_bytes(self) -> bytes:
        return ClaimFile(self.root).path().read_bytes()

    def rule(self) -> StandInRule:
        config = HarnessConfigFile().load(self.root / "harness.yaml").model_copy(update={"team": None})
        verdicts = {
            "T2.01": StartVerdict(ticket="T2.01", state=StartState.READY),
            "T2.02": StartVerdict(ticket="T2.02", state=StartState.HELD, reasons=["src/e/ is held by T1.01."]),
        }
        return StandInRule(self.root, config, verdicts)

    def board(self) -> BoardView:
        return BoardView(self.root, console=self.console, adapter=self.tool, host=self.host)

    def activity(self) -> TeamActivityView:
        return TeamActivityView(
            self.root, console=self.console, board=self.board(), clock=lambda: self.NOW, rule=self.rule()
        )

    def run(self, shown: Coroutine[None, None, ExitCode]) -> ExitCode:
        claims = self.claims_bytes()
        code = super().run(shown)
        assert self.porcelain() == ""
        assert self.claims_bytes() == claims
        return code

    def show(self, sync: bool = False, as_json: bool = False, person: Optional[str] = None) -> ExitCode:
        return self.run(self.activity().show(sync=sync, as_json=as_json, person=person))

    def lines(self) -> List[str]:
        return self.output().splitlines()

    def block(self, person: str) -> List[str]:
        """Give the indented lines under the line of one person."""
        lines = self.lines()
        starts = [index for index, line in enumerate(lines) if line.startswith(f"{person}  ")]
        assert len(starts) == 1, self.output()
        found: List[str] = []
        for line in lines[starts[0] + 1 :]:
            if not line.startswith("  "):
                break
            found.append(line)
        return found
