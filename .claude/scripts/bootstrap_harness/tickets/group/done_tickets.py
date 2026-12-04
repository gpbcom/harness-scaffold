from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Set

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class DoneTickets:
    """THE definition of done of the harness (TKT-23): the tickets that need no more work, with why.

    Attributes:
        CLOSED_ENV (str): The variable that gives the closed issues instead of GitHub, for tests.
        GITHUB_STATE (Path): The issues and links of the board, from the main checkout.
        CLOSED_LIMIT (str): The most closed issues asked of GitHub.
        ledger (TicketLedger): Reads the tickets merged and committed.
        logger (Logger): Logger instance.

    Notes:
        A ticket is done when it is merged on ``origin/develop`` (its ``EXPLAIN.md`` is there, TKT-14) or when its issue
        is closed on GitHub (done another way, or not planned). Every command that acts on tickets skips these.
    """

    CLOSED_ENV: ClassVar[str] = "HS_CLOSED_ISSUES"
    GITHUB_STATE: ClassVar[Path] = Path(".claude/github.json")
    CLOSED_LIMIT: ClassVar[str] = "1000"

    def __init__(self, ledger: Optional[TicketLedger] = None, logger: Optional[Logger] = None) -> None:
        """Create the definition of done.

        Args:
            ledger (Optional[TicketLedger]): Reads the tickets merged and committed. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.ledger = ledger if ledger else TicketLedger()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def github_state(self, main: Path) -> JsonTypes.Object:
        """Return the issues and links recorded in ``.claude/github.json``, or none when the file does not exist.

        Args:
            main (Path): The main checkout.

        Returns:
            JsonTypes.Object: The recorded state.
        """
        self.logger.debug("Github state: main %s.", main)
        path = main / self.GITHUB_STATE
        if not path.is_file():
            return {"issues": {}, "subissues": []}
        state: JsonTypes.Object = json.loads(path.read_text(encoding="utf-8"))
        return state

    def closed_issues(self, main: Path, state: JsonTypes.Object) -> Set[int]:
        """Return the numbers of the closed issues of the repository: a ticket closed on GitHub is done (TKT-20).

        Args:
            main (Path): The main checkout.
            state (JsonTypes.Object): The state of ``.claude/github.json``.

        Returns:
            Set[int]: The issue numbers.

        Notes:
            ``HS_CLOSED_ISSUES`` (comma-separated numbers) replaces the question to GitHub, for tests; without it and
            without GitHub (no ``repo`` in ``.claude/github.json``, ``gh`` missing or offline), no issue counts as
            closed.
        """
        given = os.environ.get(self.CLOSED_ENV)
        if given is not None:
            return {int(n) for n in given.split(",") if n.strip().isdigit()}
        repo = state.get("repo")
        if not isinstance(repo, str):
            return set()
        result = subprocess.run(
            [
                "gh",
                "issue",
                "list",
                "-R",
                repo,
                "--state",
                "closed",
                "--limit",
                self.CLOSED_LIMIT,
                "--json",
                "number",
                "--jq",
                ".[].number",
            ],
            cwd=main,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            self.logger.info("GitHub gave no closed issue (exit code %d).", result.returncode)
            return set()
        return {int(n) for n in result.stdout.split() if n.isdigit()}

    def done_tickets(self, main: Path, fetch: bool = False) -> Dict[str, str]:
        """Return every ticket that needs no more work, with why.

        Args:
            main (Path): The main checkout.
            fetch (bool): Whether to fetch ``develop`` first.

        Returns:
            Dict[str, str]: Why each done ticket is done, by ID.
        """
        state = self.github_state(main)
        ref = self.ledger.develop_ref(main, fetch)
        found = {ticket: f"merged on {ref}" for ticket in self.ledger.merged_tickets(main, ref)}
        closed = self.closed_issues(main, state)
        issues = state.get("issues", {})
        for ticket, issue in issues.items() if isinstance(issues, dict) else []:
            if self.ledger.TICKET_ID.match(ticket) and isinstance(issue, dict) and issue.get("number") in closed:
                found.setdefault(ticket, f"its issue #{issue['number']} is closed on GitHub")
        self.logger.debug("%d tickets are done.", len(found))
        return found

    def finished_reason(self, main: Path, ticket: str) -> str:
        """Return why a ticket needs no more work (done, or finished with its pull request open).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            str: The reason, or an empty string when the ticket still has work.
        """
        self.logger.debug("Finished reason: main %s, ticket %s.", main, ticket)
        done = self.done_tickets(main, fetch=True)
        if ticket in done:
            return f"{ticket} is already done ({done[ticket]}): there is nothing to plan or run."
        if ticket in self.ledger.finished_tickets(main, self.ledger.develop_ref(main)):
            return (
                f"{ticket} is already finished: its commit waits in the pull request of {TicketHomes.SHARED_BRANCH}. "
                f"Fix a red check with ticket_tree.py fixup --ticket {ticket} (L-70)."
            )
        return ""
