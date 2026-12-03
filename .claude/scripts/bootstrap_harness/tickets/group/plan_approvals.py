from __future__ import annotations

# Standard library imports
import os
import shlex
import subprocess
import sys
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups


class PlanApprovals:
    """The person's approval of every plan of a group that awaits it and passes ``check_plan.py`` (TKT-20).

    Attributes:
        REPOSITORY (Path): The root of the repository that holds this package.
        CHECK_PLAN_ENV (str): The variable that names another plan check, for tests.
        PLAN_AWAITING (str): The line of a plan that awaits approval.
        PLAN_APPROVED (str): The line of an approved plan.
        EVENTS_HEADER (str): The separator line of the events table of ``PROGRESS.md``.
        groups (TicketGroups): The groups and the state of their tickets.
        logger (Logger): Logger instance.

    Notes:
        Each approval is recorded in the ticket's ``PROGRESS.md``, and the ticket's card moves to Planned when the
        command runs on this repository. The PreToolUse hook asks the person before Claude runs it.
    """

    REPOSITORY: ClassVar[Path] = Path(__file__).resolve().parents[5]
    CHECK_PLAN_ENV: ClassVar[str] = "HS_CHECK_PLAN"
    PLAN_AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
    PLAN_APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    EVENTS_HEADER: ClassVar[str] = "| --- | --- | --- | --- |"

    def __init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None) -> None:
        """Create the approvals.

        Args:
            groups (Optional[TicketGroups]): The groups. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.groups = groups if groups else TicketGroups()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _record_event(self, progress: Path) -> None:
        """Add the approval to the events table of a ticket's ``PROGRESS.md``.

        Args:
            progress (Path): The ``PROGRESS.md`` of the ticket.
        """
        self.logger.debug("Record event: progress %s.", progress)
        text = progress.read_text(encoding="utf-8")
        row = (
            f"| {datetime.now().strftime('%Y-%m-%d %H:%M')} | Plan approved by the person (group approval) "
            "| 👤 person | 🟢 Approved |"
        )
        if self.EVENTS_HEADER in text:
            head, tail = text.split(self.EVENTS_HEADER, 1)
            body, rest = ([*tail.split("\n\n", 1), ""])[:2]
            text = f"{head}{self.EVENTS_HEADER}{body.rstrip()}\n{row}\n\n{rest}".rstrip() + "\n"
        progress.write_text(text, encoding="utf-8")

    ############################
    # Publicly Exposed Methods #
    ############################

    def awaiting(self, main: Path, group: List[str]) -> List[str]:
        """Return the tickets of a group whose plan awaits the person's approval.

        Args:
            main (Path): The main checkout.
            group (List[str]): The tickets of the group.

        Returns:
            List[str]: The ticket IDs, in order.
        """
        return [row.ticket for row in self.groups.rows(main, group) if row.state == "planned"]

    def check_plan_passes(self, main: Path, ticket: str) -> bool:
        """Return whether a ticket's plan passes ``check_plan.py``, or the command of ``HS_CHECK_PLAN``.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            bool: True when the check exits 0 and prints nothing.
        """
        self.logger.debug("Check plan passes: main %s, ticket %s.", main, ticket)
        command = os.environ.get(self.CHECK_PLAN_ENV)
        if command:
            args = shlex.split(command)
        else:
            script = self.REPOSITORY / ".claude/skills/ticket/scripts/check_plan.py"
            args = [sys.executable, str(script), ticket, "--root", str(main)]
        result = subprocess.run(args, cwd=main, capture_output=True, text=True, check=False)
        return result.returncode == 0 and not result.stdout.strip()

    def approve(self, main: Path, ticket: str) -> str:
        """Approve one plan that awaits approval, when it passes ``check_plan.py``, and return the line to print.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            str: ``🟢 <ID>: plan approved``, or the ``❌`` line of a plan left awaiting approval.
        """
        folder = self.groups.rule.ledger.folder_of(main, ticket)
        if not self.check_plan_passes(main, ticket):
            self.logger.info("The plan of %s fails check_plan.py.", ticket)
            return f"❌ {ticket}: PLAN.md fails check_plan.py, left awaiting approval."
        plan = folder / "PLAN.md"
        plan.write_text(
            plan.read_text(encoding="utf-8").replace(self.PLAN_AWAITING, self.PLAN_APPROVED, 1), encoding="utf-8"
        )
        progress = folder / "PROGRESS.md"
        if progress.is_file():
            self._record_event(progress)
        if main.resolve() == self.REPOSITORY.resolve():
            board = self.REPOSITORY / ".claude" / "scripts" / "github" / "board.py"
            subprocess.run(
                [sys.executable, str(board), "move", "--ticket", ticket, "--status", "planned"],
                cwd=main,
                capture_output=True,
                check=False,
            )
        self.logger.info("Approved the plan of %s.", ticket)
        return f"🟢 {ticket}: plan approved"
