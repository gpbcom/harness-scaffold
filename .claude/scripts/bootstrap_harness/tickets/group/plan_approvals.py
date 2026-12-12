from __future__ import annotations

# Standard library imports
import os
import shlex
import subprocess
import sys
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.group.group_report import GroupReport
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows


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

        - **The group approval is never silent**: ``approve_group`` returns one line per ticket of the group, and its
          code is 1 when a plan is missing, fails its check or is being written, or when a stopped ticket's run is live.
        - **A stopped ticket's changed plan is taken**: a ticket that is running with a plan that awaits approval again
          is approved with ``resumed``, which keeps its card and never touches ``.git/erp/<ID>/``, so the next run
          resumes with the new plan (TKT-11).
        - The command of ``HS_CHECK_PLAN`` receives the ticket ID as its last argument.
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

    def _record_event(self, progress: Path, resumed: bool = False) -> None:
        """Add the approval to the events table of a ticket's ``PROGRESS.md``.

        Args:
            progress (Path): The ``PROGRESS.md`` of the ticket.
            resumed (bool): Whether the plan is the changed plan of a stopped ticket.
        """
        self.logger.debug("Record event: progress %s, resumed %s.", progress, resumed)
        what = "Plan approved by the person (group approval)"
        if resumed:
            what = "Changed plan approved by the person (group approval), the next run resumes with it"
        text = progress.read_text(encoding="utf-8")
        row = f"| {datetime.now().strftime('%Y-%m-%d %H:%M')} | {what} | 👤 person | 🟢 Approved |"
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
            args = [*shlex.split(command), ticket]
        else:
            script = self.REPOSITORY / ".claude/skills/ticket/scripts/check_plan.py"
            args = [sys.executable, str(script), ticket, "--root", str(main)]
        result = subprocess.run(args, cwd=main, capture_output=True, text=True, check=False)
        return result.returncode == 0 and not result.stdout.strip()

    def approve(self, main: Path, ticket: str, resumed: bool = False) -> str:
        """Approve one plan that awaits approval, when it passes ``check_plan.py``, and return the line to print.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            resumed (bool): Whether the ticket is stopped and this is its changed plan.

        Returns:
            str: ``🟢 <ID>: plan approved``, the line of a changed plan, or the ``❌`` line of a plan left awaiting.

        Notes:
            - A changed plan keeps the card where it is and never touches ``.git/erp/<ID>/``.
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
            self._record_event(progress, resumed)
        if resumed:
            self.logger.info("Approved the changed plan of %s.", ticket)
            return f"🟢 {ticket}: changed plan approved, the next run resumes with it"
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

    def approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]:
        """Approve the plans of a group and report every ticket, one line each.

        Args:
            main (Path): The main checkout.
            group (List[str]): The tickets of the group.

        Returns:
            Tuple[List[str], int]: The lines, in order, and the exit code: 1 when a line starts with ``❌``, else 0.
        """
        if not group:
            self.logger.info("No ticket of the group is left to approve.")
            return ["🏁 No ticket of the group is left to approve."], 0
        lines: List[str] = []
        for row in self.groups.rows(main, group):
            ticket = row.ticket
            match row.state:
                case "planned":
                    lines.append(self.approve(main, ticket))
                case "running" if self.groups.rule.plans.plan_state(main, ticket) == "planned":
                    if ticket in self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW):
                        self.logger.warning("The run of %s is live, its changed plan is left.", ticket)
                        lines.append(f"❌ {ticket}: its run is live, its changed plan is approved once the run stops.")
                    else:
                        lines.append(self.approve(main, ticket, resumed=True))
                case "no_plan":
                    lines.append(f"❌ {ticket}: no PLAN.md, nothing to approve.")
                case "planning":
                    lines.append(f"❌ {ticket}: PLAN.md is being written, nothing to approve yet.")
                case "approved":
                    lines.append(f"✅ {ticket}: plan already approved.")
                case state:
                    lines.append(f"➖ {ticket}: {GroupReport.LABEL[state]}, nothing to approve.")
        code = 1 if any(line.startswith("❌") for line in lines) else 0
        self.logger.info("Approved the group: %d lines, code %d.", len(lines), code)
        return lines, code
