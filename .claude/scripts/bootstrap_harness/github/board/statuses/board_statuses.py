from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Set, cast

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class BoardStatuses:
    """The column of every phase, epic and ticket of the board, from the repository's own state (TKT-17).

    Attributes:
        config (BoardConfig): Where the board lives.
        graph (JsonTypes.Object): The ticket graph.
        phases (List[Dict[str, str]]): The phases of the roadmap.
        epics (List[Dict[str, str]]): The epics of the roadmap.
        tickets (List[Dict[str, str]]): The tickets of the roadmap.
        done (Set[str]): The tickets that are done.
        finished (Set[str]): The tickets whose pull request is open or merged.
        open (Set[str]): The tickets with a run that is open.
        homes (TicketHomes): Finds a ticket's worktree.
        logger (Logger): Logger instance.

    Notes:
        - A ticket's column comes from its own files: Done when merged, In review once its commit is made or its
          ``PROGRESS.md`` says so, Running while it has a worktree or an open run, Planned once its ``PLAN.md`` exists
          and awaits approval or is approved, else Ready when every prerequisite is done and Backlog otherwise.
        - A column the local cache holds as Running or In review is kept, unless the ticket is done.
    """

    def __init__(
        self,
        config: BoardConfig,
        graph: JsonTypes.Object,
        phases: List[Dict[str, str]],
        epics: List[Dict[str, str]],
        tickets: List[Dict[str, str]],
        done: Set[str],
        finished: Set[str],
        open_tickets: Set[str],
        homes: Optional[TicketHomes] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge of the columns.

        Args:
            config (BoardConfig): Where the board lives.
            graph (JsonTypes.Object): The ticket graph.
            phases (List[Dict[str, str]]): The phases of the roadmap.
            epics (List[Dict[str, str]]): The epics of the roadmap.
            tickets (List[Dict[str, str]]): The tickets of the roadmap.
            done (Set[str]): The tickets that are done.
            finished (Set[str]): The tickets whose pull request is open or merged.
            open_tickets (Set[str]): The tickets with a run that is open.
            homes (Optional[TicketHomes]): Finds a ticket's worktree. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config
        self.graph = graph
        self.phases = phases
        self.epics = epics
        self.tickets = tickets
        self.done = done
        self.finished = finished
        self.open = open_tickets
        self.homes = homes if homes else TicketHomes()

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_ahead(self, home: Path) -> bool:
        """Tell whether a ticket's worktree holds its commit already (finish ran: the pull request is open).

        Args:
            home (Path): The ticket's worktree.

        Returns:
            bool: Whether the worktree is ahead of ``origin/develop``.
        """
        result = subprocess.run(
            ["git", "-C", str(home), "rev-list", "--count", "origin/develop..HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        ahead = result.returncode == 0 and result.stdout.strip() not in ("", "0")
        self.logger.debug("The worktree %s is ahead of origin/develop: %s.", home, ahead)
        return ahead

    ############################
    # Publicly Exposed Methods #
    ############################

    def local_status(self, ticket: str) -> str:
        """Return the column a ticket's own state on disk gives it.

        Args:
            ticket (str): The ticket ID.

        Returns:
            str: The key of the column.
        """
        self.logger.debug("Reading the column of %s from its state on disk.", ticket)
        if ticket in self.done:
            return "done"
        home = self.homes.find_home(self.config.root, ticket)
        folder = (home or self.config.main) / "docs" / "tickets" / ticket
        progress = (folder / "PROGRESS.md").read_text(encoding="utf-8") if (folder / "PROGRESS.md").is_file() else ""
        if ticket in self.finished or re.search(r"In review|Pull request", progress):
            return "review"
        if home is not None and self._git_ahead(home):
            return "review"
        if ticket in self.open or home is not None or re.search(r"\*\*Status:\*\* 🔄", progress):
            return "running"
        plan = folder / "PLAN.md"
        if plan.is_file() and "Awaiting approval" in plan.read_text(encoding="utf-8"):
            return "planned"
        if plan.is_file() and "🟢 Approved" in plan.read_text(encoding="utf-8"):
            return "planned"
        graph_tickets = cast(Dict[str, JsonTypes.Object], self.graph["tickets"])
        deps = cast(List[str], graph_tickets[ticket]["deps"])
        ready = all(d in self.done for d in deps) and "field" not in graph_tickets[ticket]
        self.logger.debug("%s waits in the %s column.", ticket, "ready" if ready else "backlog")
        return "ready" if ready else "backlog"

    def parent_status(self, children: List[str], statuses: Dict[str, str]) -> str:
        """Return the column of an epic or a phase from its children's.

        Args:
            children (List[str]): The IDs of the children.
            statuses (Dict[str, str]): The column of each card known so far.

        Returns:
            str: The key of the column.

        Notes:
            It is Done when every child is, Running while a child is planned, running or in review, or once some are
            done and others not, Ready when a child can start, and Backlog otherwise: a parent whose children only wait
            never shows as Running.
        """
        values = [statuses[c] for c in children if c in statuses]
        self.logger.debug("Reading the column of a parent from %d children.", len(values))
        if values and all(v == "done" for v in values):
            return "done"
        if any(v in ("planned", "running", "review", "done") for v in values):
            return "running"
        if any(v == "ready" for v in values):
            return "ready"
        return "backlog"

    def statuses(self) -> Dict[str, str]:
        """Return the column of every phase, epic and ticket.

        Returns:
            Dict[str, str]: The key of the column of each card.
        """
        cache = self.config.cache
        cached = json.loads(cache.read_text(encoding="utf-8")).get("status", {}) if cache.is_file() else {}
        result: Dict[str, str] = {}
        for ticket in self.tickets:
            local = self.local_status(ticket["id"])
            kept = cached.get(ticket["id"])
            result[ticket["id"]] = kept if kept in ("running", "review") and local not in ("done",) else local
        for epic in self.epics:
            result[epic["id"]] = self.parent_status([t["id"] for t in self.tickets if t["epic"] == epic["id"]], result)
        for phase in self.phases:
            result[phase["id"]] = self.parent_status([e["id"] for e in self.epics if e["phase"] == phase["id"]], result)
        self.logger.debug("Gave a column to %d cards.", len(result))
        return result
