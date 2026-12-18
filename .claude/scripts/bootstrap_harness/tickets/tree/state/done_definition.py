from __future__ import annotations

# Standard library imports
import json
import os
import re
import subprocess
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class DoneDefinition:
    """THE definition of done of the harness (TKT-23): a ticket merged on ``develop``, or whose issue is closed.

    Attributes:
        TICKET_ID (re.Pattern[str]): A ticket ID, such as ``T0.10``.
        CLOSED_ENV (str): The variable that gives the closed issues instead of GitHub, for tests.
        GITHUB_STATE (Path): The issues and links of the board, from the main checkout.
        CLOSED_LIMIT (str): The most closed issues asked of GitHub.
        CLOSED_TTL_S (float): How long the closed issues GitHub gave are reused, in seconds.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.
        _closed (Dict[str, Tuple[float, Set[int]]]): The closed issues GitHub gave, by repository, with when.

    Notes:
        - A ticket is done when it is merged on ``origin/develop`` (its ``EXPLAIN.md`` is there, TKT-14) or when its
          issue is closed on GitHub (done another way, or not planned). ``DoneTickets``, the ledger, the states and the
          checks all read it here, so that **a done ticket never counts as open nor holds a file, whatever worktree or
          state it left behind** (TKT-16, L-106).
        - It sits below the ledger and the states, which read it, and reads git and ``.claude/github.json`` only.
        - Without a remote, ``develop`` stands for ``origin/develop``; without GitHub, no issue counts as closed
          (TKT-24).
    """

    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"^T\d+\.\d{2}$")
    CLOSED_ENV: ClassVar[str] = "HS_CLOSED_ISSUES"
    GITHUB_STATE: ClassVar[Path] = Path(".claude/github.json")
    CLOSED_LIMIT: ClassVar[str] = "1000"
    CLOSED_TTL_S: ClassVar[float] = 60.0

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the definition of done.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)
        self._closed: Dict[str, Tuple[float, Set[int]]] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _asked_numbers(self, state: JsonTypes.Object, tickets: Set[str]) -> Dict[str, int]:
        """Return the issue number of each ticket that has one on the board.

        Args:
            state (JsonTypes.Object): The state of ``.claude/github.json``.
            tickets (Set[str]): The tickets to judge.

        Returns:
            Dict[str, int]: The issue number, by ticket.
        """
        issues = state.get("issues", {})
        found: Dict[str, int] = {}
        for ticket, issue in issues.items() if isinstance(issues, dict) else []:
            number = issue.get("number") if isinstance(issue, dict) else None
            if ticket in tickets and self.TICKET_ID.match(ticket) and isinstance(number, int):
                found[ticket] = number
        self.logger.debug("%d of %d tickets have an issue.", len(found), len(tickets))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def develop_ref(self, main: Path, fetch: bool = False) -> str:
        """Return ``origin/develop`` when the remote has it (fetched first when asked), else ``develop``.

        Args:
            main (Path): The main checkout.
            fetch (bool): Whether to fetch ``develop`` first.

        Returns:
            str: The reference.
        """
        self.logger.debug("Develop ref: main %s.", main)
        if self.git.has_remote(main):
            if fetch:
                self.git.command(main, "fetch", "--quiet", self.git.REMOTE, self.git.DEVELOP, check=False)
            remote = f"{self.git.REMOTE}/{self.git.DEVELOP}"
            if self.git.command(main, "rev-parse", "--verify", "--quiet", remote, check=False)[0] == 0:
                return remote
        return self.git.DEVELOP

    def merged_tickets(self, main: Path, ref: str) -> Set[str]:
        """Return the tickets merged on ``ref``: those whose ``EXPLAIN.md`` is committed there (TKT-14).

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.

        Returns:
            Set[str]: The ticket IDs.
        """
        self.logger.debug("Merged tickets: main %s, ref %s.", main, ref)
        names = self.git.command(main, "ls-tree", "-r", "--name-only", ref, "docs/tickets", check=False)[1].splitlines()
        return {name.split("/")[2] for name in names if name.endswith("/EXPLAIN.md")}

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
            - ``HS_CLOSED_ISSUES`` (comma-separated numbers) replaces the question to GitHub, for tests; without it
              and without GitHub (no ``repo`` in ``.claude/github.json``, ``gh`` missing or offline), no issue counts
              as closed.
            - What GitHub gave is reused for ``CLOSED_TTL_S``, as the open tickets are read many times by one
              command.
        """
        given = os.environ.get(self.CLOSED_ENV)
        if given is not None:
            return {int(n) for n in given.split(",") if n.strip().isdigit()}
        repo = state.get("repo")
        if not isinstance(repo, str):
            return set()
        asked = self._closed.get(repo)
        if asked is not None and time.monotonic() - asked[0] < self.CLOSED_TTL_S:
            self.logger.debug("The closed issues of %s are reused.", repo)
            return set(asked[1])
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
        closed = {int(n) for n in result.stdout.split() if n.isdigit()} if result.returncode == 0 else set()
        if result.returncode != 0:
            self.logger.info("GitHub gave no closed issue (exit code %d).", result.returncode)
        self._closed[repo] = (time.monotonic(), closed)
        return set(closed)

    def done_tickets(self, main: Path, fetch: bool = False, among: Optional[Set[str]] = None) -> Dict[str, str]:
        """Return every ticket that needs no more work, with why.

        Args:
            main (Path): The main checkout.
            fetch (bool): Whether to fetch ``develop`` first.
            among (Optional[Set[str]]): The only tickets to judge, every one when not given.

        Returns:
            Dict[str, str]: Why each done ticket is done, by ID.

        Notes:
            With ``among``, GitHub is asked only when one of those tickets is not merged and has an issue, so that
            the open tickets are read without a question to GitHub when none can be closed.
        """
        if among is not None and not among:
            return {}
        state = self.github_state(main)
        ref = self.develop_ref(main, fetch)
        merged = self.merged_tickets(main, ref)
        found = {ticket: f"merged on {ref}" for ticket in merged if among is None or ticket in among}
        issues = state.get("issues", {})
        judged = set(issues) if among is None and isinstance(issues, dict) else set(among or ()) - set(found)
        numbers = self._asked_numbers(state, judged)
        closed = self.closed_issues(main, state) if numbers else set()
        for ticket, number in numbers.items():
            if number in closed:
                found.setdefault(ticket, f"its issue #{number} is closed on GitHub")
        self.logger.debug("%d tickets are done.", len(found))
        return found
