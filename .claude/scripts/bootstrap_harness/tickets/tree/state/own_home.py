from __future__ import annotations

# Standard library imports
import fcntl
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.tickets.tree.work.shared_branch import SharedBranch


class OwnHome:
    """The worktree of a ticket that shares only mergeable files with another open ticket (TKT-16).

    Attributes:
        PREPARE_LOCK (str): The name of the lock that makes one ticket prepared at a time.
        shared (SharedBranch): Prepares the ticket in its home.
        homes (TicketHomes): Finds and names the homes.
        states (TicketStates): Reads the tickets' states.
        rule (StartRule): Says which files two tickets share, and which tickets hold them.
        logger (Logger): Logger instance.

    Notes:
        - The first running ticket lives in the main checkout. One that would change a file another open ticket
          changes too gets its own worktree, ``<repository>-tickets/<ID>/`` on ``feature/<ID>`` from
          ``origin/develop``, its own commit and its own pull request, so neither sees the other's lines.
        - Its folder ``docs/tickets/<ID>/`` moves there, and **a link to it stays in the main checkout** until the
          ticket is finished: the person and every command still find ``PLAN.md`` where it was.
        - One ``prepare`` runs at a time: of two tickets that start at once, the second sees the first.
        - A ticket already prepared stays where it is.
    """

    PREPARE_LOCK: ClassVar[str] = "prepare.lock"

    def __init__(self, shared: SharedBranch, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None:
        """Create the own homes.

        Args:
            shared (SharedBranch): Prepares the ticket in its home.
            rule (Optional[StartRule]): The start rule. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.shared = shared
        self.homes: TicketHomes = shared.homes
        self.states: TicketStates = shared.states
        self.rule = rule if rule else StartRule()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_prepared(self, main: Path, ticket: str) -> bool:
        """Tell whether a ticket already has a home: its state, or its own worktree.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            bool: True when ``prepare`` already ran for it.
        """
        prepared = ticket in self.states.open_states(main) or self.homes.find_home(main, ticket) is not None
        self.logger.debug("%s is prepared: %s.", ticket, prepared)
        return prepared

    def _open(self, main: Path, ticket: str) -> Path:
        """Create the worktree of a ticket, move its folder there and leave a link to it.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            Path: The worktree.
        """
        home = self.homes.tickets_root(main) / ticket
        home.parent.mkdir(parents=True, exist_ok=True)
        start = self.shared.shared_start(main)
        branch = self.homes.ticket_branch(ticket)
        self.shared.git.command(main, "worktree", "add", "--quiet", "--no-track", "-B", branch, str(home), start)
        link = main / self.states.ticket_folder(ticket).rstrip("/")
        if link.is_dir() and not link.is_symlink():
            folder = home / self.states.ticket_folder(ticket)
            shutil.copytree(link, folder, dirs_exist_ok=True)
            shutil.rmtree(link)
            link.symlink_to(folder, target_is_directory=True)
        self.logger.info("Gave %s its own worktree %s.", ticket, home)
        return home

    ############################
    # Publicly Exposed Methods #
    ############################

    def wanted(self, main: Path, ticket: str) -> bool:
        """Tell whether a ticket that starts needs its own worktree.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            bool: True when a ticket open or not merged yet changes a file of its plan too.
        """
        if self._is_prepared(main, ticket):
            return False
        sharers: Dict[str, str] = self.rule.sharers(main, ticket)
        self.logger.debug("%s shares files with %d tickets.", ticket, len(sharers))
        return bool(sharers)

    def prepare(self, top: Path, ticket: str, mark_readmes: bool = False) -> JsonTypes.Object:
        """Prepare a ticket in the main checkout, or in its own worktree when it shares a file with another ticket.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            mark_readmes (bool): Whether an own worktree whose only conflicts with ``develop`` are READMEs gets their
                merge with conflict markers, instead of a refusal (L-126).

        Returns:
            JsonTypes.Object: The result of ``SharedBranch.prepare``.
        """
        main = self.shared.git.main_checkout(top)
        lock_path = self.shared.git.common_dir(main) / self.states.STATE_FOLDER / self.PREPARE_LOCK
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("w", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not self.homes.is_worker(top) and self.wanted(main, ticket):
                self._open(main, ticket)
            self.logger.debug("Preparing %s from %s.", ticket, top)
            return self.shared.prepare(top, ticket, mark_readmes)
