from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.group.models.group_row import GroupRow
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class GroupReport:
    """The states of a group's tickets (TKT-20): their icons and labels, the lines of ``resolve`` and the pull request.

    Attributes:
        STATES (Tuple[Tuple[str, str, str], ...]): Each state of a ticket, with its icon and its label, in report order.
        ICON (Dict[str, str]): The icon of each state.
        LABEL (Dict[str, str]): The label of each state.
        PR_JQ (str): The filter of the open pull request of a branch: its number and its head commit.
        CHECKS_JQ (str): The filter of the checks of a commit: the latest run of each check name, counted as
            ``success``, ``failure``, ``pending`` or ``skipped``.
        groups (TicketGroups): The groups and the state of their tickets.
        logger (Logger): Logger instance.

    Notes:
        - The report of ``watch`` is the progress report of ``bootstrap_harness.reports.progress.report`` (TKT-9), one
          template for ``tickets.py watch`` and ``progress.py watch``: it takes the icons and labels from here.
        - **Every conclusion of a check counts somewhere** (L-143): ``success`` is ✅, ``neutral`` and ``skipped`` are
          ⏭️, no conclusion yet is ⏳, and every other one (``failure``, ``cancelled``, ``timed_out``,
          ``action_required``, ``startup_failure``, ``stale``) is ❌, as none of them lets ``automerge.yml`` merge. On
          2026-12-21 the macOS job of #437 was cancelled, GitHub having no runner, and the line read ``✅8 ❌0 ⏳0
          ⏭️1``.
        - **Only the latest run of each check name counts**, the one with the highest ``id``: after
          ``gh run rerun --failed`` the commit holds both the cancelled run and its rerun.
    """

    STATES: ClassVar[Tuple[Tuple[str, str, str], ...]] = (
        ("merged", "🏁", "merged"),
        ("review", "👀", "in review"),
        ("code_review", "🔍", "awaits your code review"),
        ("running", "🔄", "running"),
        ("approved", "✅", "approved"),
        ("planned", "📝", "plan awaits approval"),
        ("planning", "🛠️", "plan being written"),
        ("no_plan", "⬜", "no plan"),
    )
    ICON: ClassVar[Dict[str, str]] = {name: icon for name, icon, _ in STATES}
    LABEL: ClassVar[Dict[str, str]] = {name: label for name, _, label in STATES}
    PR_JQ: ClassVar[str] = '.[0] | "\\(.number) \\(.headRefOid)"'
    CHECKS_JQ: ClassVar[str] = (
        "[.check_runs | group_by(.name)[] | max_by(.id) | .conclusion"
        ' | if . == null then "pending" elif . == "success" then "success"'
        ' elif . == "neutral" or . == "skipped" then "skipped" else "failure" end]'
        ' | group_by(.) | map("\\(.[0])=\\(length)") | join(" ")'
    )

    def __init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None) -> None:
        """Create the report.

        Args:
            groups (Optional[TicketGroups]): The groups. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.groups = groups if groups else TicketGroups()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def row_lines(self, found: List[GroupRow]) -> List[str]:
        """Return one line per ticket of a group: its state, its title, what it waits for and whether it may start.

        Args:
            found (List[GroupRow]): The rows of the group.

        Returns:
            List[str]: The lines.
        """
        self.logger.debug("Row lines: %d found.", len(found))
        lines: List[str] = []
        for row in found:
            waits = f" · ⛓️ waits for {', '.join(row.waits_for)}" if row.waits_for else ""
            start = " · ▶️ may start" if row.can_start else ""
            lines.append(
                f"{self.ICON[row.state]} {row.ticket}  {row.title[:60]} · {self.LABEL[row.state]}{waits}{start}"
            )
        return lines

    def pull_request_line(self, main: Path, ticket: str) -> str:
        """Return the pull request holding a finished ticket and its checks, when GitHub can be asked.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.

        Returns:
            str: `` · #<number> ✅.. ❌.. ⏳.. ⏭️..``, or an empty string.
        """
        self.logger.debug("Pull request line: main %s, ticket %s.", main, ticket)
        ledger = self.groups.rule.ledger
        if not ledger.git.has_remote(main):
            return ""
        own = ticket in ledger.states.open_states(main) or ticket not in ledger.open_tickets(main)
        branch = TicketHomes.SHARED_BRANCH if own else f"{TicketHomes.BRANCH_PREFIX}{ticket}"
        result = subprocess.run(
            [
                "gh",
                "pr",
                "list",
                "--head",
                branch,
                "--state",
                "open",
                "--json",
                "number,headRefOid",
                "--jq",
                self.PR_JQ,
            ],
            cwd=main,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0 or not result.stdout.strip() or result.stdout.strip() == "null":
            return ""
        number, sha = result.stdout.split()
        runs = subprocess.run(
            ["gh", "api", f"repos/{{owner}}/{{repo}}/commits/{sha}/check-runs?per_page=100", "--jq", self.CHECKS_JQ],
            cwd=main,
            capture_output=True,
            text=True,
            check=False,
        )
        return self.checks_text(number, runs.stdout if runs.returncode == 0 else "")

    def checks_text(self, number: str, counts: str) -> str:
        """Return the end of a pull request's line: its number and its checks by state.

        Args:
            number (str): The number of the pull request.
            counts (str): What ``CHECKS_JQ`` printed, ``<state>=<count>`` separated by spaces, or an empty string.

        Returns:
            str: `` · #<number> ✅.. ❌.. ⏳.. ⏭️..``.
        """
        tally = dict(part.split("=") for part in counts.split())
        self.logger.debug("Checks of pull request #%s: %s.", number, tally)
        return (
            f" · #{number} ✅{tally.get('success', 0)} ❌{tally.get('failure', 0)} "
            f"⏳{tally.get('pending', 0)} ⏭️{tally.get('skipped', 0)}"
        )
