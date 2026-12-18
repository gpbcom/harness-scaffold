from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.done_definition import DoneDefinition
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class TicketLedger:
    """Where each ticket stands in git: merged on ``develop``, committed on ``feature/tickets``, or open, and where.

    Attributes:
        TICKET_ID (re.Pattern[str]): A ticket ID, such as ``T0.10``, as the definition of done reads it.
        git (TicketGit): Runs git.
        states (TicketStates): Reads the open tickets' states.
        text (TicketText): Sorts the ticket IDs.
        logger (Logger): Logger instance.

    Notes:
        Every running ticket shares the main checkout and the branch ``feature/tickets``; a ticket started before
        TKT-16 shared the checkout keeps its own worktree on ``feature/<ID>`` until ``tickets.py prune`` removes it.
        **A done ticket is never open** (TKT-23, ``DoneDefinition``), whatever worktree or state it left behind (L-106).
    """

    TICKET_ID: ClassVar[re.Pattern[str]] = DoneDefinition.TICKET_ID

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        states: Optional[TicketStates] = None,
        text: Optional[TicketText] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the ledger.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): Reads the states. Defaults to new ones on ``git``.
            text (Optional[TicketText]): Sorts the ticket IDs. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.text = text if text else TicketText()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _homes(self, main: Path) -> Dict[str, Path]:
        """Return every ticket recorded as running with its home, the done ones included.

        Args:
            main (Path): The main checkout.

        Returns:
            Dict[str, Path]: Each ticket's home: the main checkout, or its own worktree on ``feature/<ID>``.
        """
        self.logger.debug("Homes: main %s.", main)
        prefix = TicketHomes.BRANCH_PREFIX
        found: Dict[str, Path] = {ticket: main for ticket in self.states.open_states(main)}
        for path, branch in self.git.worktrees(main):
            legacy = branch[len(prefix) :] if branch.startswith(prefix) else ""
            if self.TICKET_ID.match(legacy):
                found[legacy] = path
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def key(self, ticket: str) -> Tuple[int, int]:
        """Return the sort key of a ticket ID: its phase, then its number.

        Args:
            ticket (str): A ticket ID.

        Returns:
            Tuple[int, int]: The key.
        """
        return self.text.key(ticket)

    def develop_ref(self, main: Path, fetch: bool = False) -> str:
        """Return ``origin/develop`` when the remote has it (fetched first when asked), else ``develop``.

        Args:
            main (Path): The main checkout.
            fetch (bool): Whether to fetch ``develop`` first.

        Returns:
            str: The reference, as the definition of done reads it.
        """
        return self.states.done.develop_ref(main, fetch)

    def merged_tickets(self, main: Path, ref: str) -> Set[str]:
        """Return the tickets merged on ``ref``: those whose ``EXPLAIN.md`` is committed there (TKT-14).

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.

        Returns:
            Set[str]: The ticket IDs, as the definition of done reads them.
        """
        return self.states.done.merged_tickets(main, ref)

    def finished_tickets(self, main: Path, ref: str) -> Set[str]:
        """Return the tickets committed, but not merged yet: on ``feature/tickets`` or on a legacy ``feature/<ID>``.

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.

        Returns:
            Set[str]: The ticket IDs.
        """
        self.logger.debug("Finished tickets: main %s, ref %s.", main, ref)
        prefix, shared = TicketHomes.BRANCH_PREFIX, TicketHomes.SHARED_BRANCH
        found: Set[str] = set()
        heads = self.git.command(main, "for-each-ref", "--format=%(refname:short)", f"refs/heads/{prefix}", check=False)
        for branch in heads[1].splitlines():
            legacy = branch[len(prefix) :]
            subjects = self.git.command(main, "log", "--format=%s", f"{ref}..{branch}", check=False)[1].splitlines()
            if branch == shared:
                found |= {m.group(1) for m in map(TicketPublisher.TICKET_SUBJECT.match, subjects) if m}
            elif self.TICKET_ID.match(legacy) and subjects:
                found.add(legacy)
        return found

    def open_tickets(self, main: Path) -> Dict[str, Path]:
        """Return every running ticket with its home: the main checkout, or a worktree from before TKT-16.

        Args:
            main (Path): The main checkout.

        Returns:
            Dict[str, Path]: Each open ticket's home, in ID order, the done tickets left out (TKT-23).

        Notes:
            A done ticket, merged on ``develop`` or its issue closed, is never open, whatever it left behind: a clean
            worktree on ``feature/<ID>`` made it look open, held its files and refused another ticket's (L-106).
        """
        self.logger.debug("Open tickets: main %s.", main)
        homes = self._homes(main)
        done = self.states.done.done_tickets(main, among=set(homes))
        if done:
            self.logger.info("Done tickets are not open, whatever they left behind: %s.", ", ".join(sorted(done)))
        found = {ticket: home for ticket, home in homes.items() if ticket not in done}
        return dict(sorted(found.items(), key=lambda item: self.key(item[0])))

    def home_of(self, main: Path, ticket: str) -> Path:
        """Return the checkout a ticket runs in: its own worktree, or the main checkout.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            Path: The checkout.
        """
        self.logger.debug("Home of: main %s, ticket %s.", main, ticket)
        return self._homes(main).get(ticket, main)

    def folder_of(self, main: Path, ticket: str) -> Path:
        """Return the documents folder of a ticket, in the worktree it runs in or the main checkout.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            Path: Its ``docs/tickets/<ID>/`` folder.
        """
        self.logger.debug("Folder of: main %s, ticket %s.", main, ticket)
        return self.home_of(main, ticket) / "docs" / "tickets" / ticket
