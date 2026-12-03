from __future__ import annotations

# Standard library imports
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.tickets.planning.planner_facts import PlannerFacts
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class PlannerFactsCommand(HarnessCommand):
    """The command ``planner_facts.py --ticket <ID> [--stdout]``: the facts a plan needs, before the planner runs.

    Attributes:
        USAGE (str): What the command prints to stderr when its arguments are wrong.
        TICKET_ID (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        FACTS_FILE (str): The page, in the ticket's folder.
        STDOUT_OPTION (str): The option that prints the page instead of writing it.
        TICKET_OPTION (str): The option that names the ticket.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        Gather, before the planner runs, the facts every plan needs, so that the planner reads them instead of
        searching.
        ``python3 .claude/scripts/tickets/planning/planner_facts.py --ticket T1.07`` (run from the main checkout) writes
        ``docs/tickets/<ID>/tests-evidences/planner-facts.md`` and prints its path with a one-line summary (LV-P0-06,
        TKT-3); ``--stdout`` prints the page instead and writes nothing. Wrong arguments print the usage and exit 2,
        and a
        folder outside a repository exits 1. The page is written by ``PlannerFacts`` of
        ``bootstrap_harness.tickets.planning``.
    """

    USAGE: ClassVar[str] = "usage: planner_facts.py --ticket <ID> [--stdout]"
    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"^T\d{1,2}\.\d{2}$")
    FACTS_FILE: ClassVar[str] = "tests-evidences/planner-facts.md"
    STDOUT_OPTION: ClassVar[str] = "--stdout"
    TICKET_OPTION: ClassVar[str] = "--ticket"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.git = TicketGit()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Write the facts page of one ticket and print where it is, or print the page.

        Args:
            argv (List[str]): ``--ticket <ID> [--stdout]``.

        Returns:
            int: 0 when done, 1 outside a repository, 2 when the arguments are wrong.
        """
        args = list(argv)
        to_stdout = self.STDOUT_OPTION in args
        args = [arg for arg in args if arg != self.STDOUT_OPTION]
        if len(args) != 2 or args[0] != self.TICKET_OPTION or not self.TICKET_ID.match(args[1]):
            self.logger.info("Refused the arguments of planner_facts.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        ticket = args[1]
        try:
            main_dir = self.git.main_checkout(self.git.top_of(Path.cwd()))
        except SETicketTreeError as error:
            self.logger.info("No main checkout for the planner facts (%s).", type(error).__name__)
            print(f"❌ {error}", file=sys.stderr)
            return 1
        page, counts = PlannerFacts(StartRule(), CheckTools(), self.git).facts(main_dir, ticket)
        if to_stdout:
            print(page, end="")
            return 0
        target = main_dir / "docs" / "tickets" / ticket / self.FACTS_FILE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding="utf-8")
        summary = ", ".join(f"{count} {name}" for name, count in counts.items())
        print(f"docs/tickets/{ticket}/{self.FACTS_FILE} ({summary})")
        return 0
