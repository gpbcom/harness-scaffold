from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class TicketHomes:
    """Where a ticket lives: its home, the main checkout every running ticket shares, and the workers' worktrees.

    Attributes:
        BRANCH_PREFIX (str): The GitFlow prefix of a feature branch (TKT-15).
        LEGACY_PREFIX (str): The prefix of a ticket's branch before TKT-15.
        TICKETS_SUFFIX (str): The suffix of the folder of the tickets' own worktrees, beside the main checkout.
        SHARED_BRANCH (str): The branch every running ticket shares (TKT-16).
        WORKTREE_BRANCH_PREFIX (str): The prefix of a worker worktree's branch.
        TICKET_BRANCH (re.Pattern[str]): The branch of a ticket that has its own worktree.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - A ticket lives in the main checkout, on ``feature/tickets``. One that shares a mergeable file with another
          open ticket has its own worktree on ``feature/<ID>`` until it is merged (``OwnHome``, TKT-16).
        - A worker worktree is a linked worktree on a ``worktree-`` branch: its work is handed off, never integrated
          in place.
    """

    BRANCH_PREFIX: ClassVar[str] = "feature/"
    LEGACY_PREFIX: ClassVar[str] = "ticket/"
    TICKETS_SUFFIX: ClassVar[str] = "-tickets"
    SHARED_BRANCH: ClassVar[str] = "feature/tickets"
    WORKTREE_BRANCH_PREFIX: ClassVar[str] = "worktree-"
    TICKET_BRANCH: ClassVar[re.Pattern[str]] = re.compile(r"^feature/T\d{1,2}\.\d{2}$")

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the access to the homes.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_branch(self, ticket: str) -> str:
        """Return the GitFlow branch of a ticket (TKT-15).

        Args:
            ticket (str): The ticket ID.

        Returns:
            str: ``feature/<ID>``.
        """
        return f"{self.BRANCH_PREFIX}{ticket}"

    def find_home(self, top: Path, ticket: str) -> Optional[Path]:
        """Return the worktree a ticket started in before TKT-16 shared the main checkout.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            Optional[Path]: The worktree on ``feature/<ID>`` or ``ticket/<ID>``, or ``None``.
        """
        self.logger.debug("Find home: top %s, ticket %s.", top, ticket)
        for path, branch in self.git.worktrees(top):
            if branch in (self.ticket_branch(ticket), f"{self.LEGACY_PREFIX}{ticket}"):
                return path
        return None

    def home_of(self, top: Path, ticket: str) -> Path:
        """Return the ticket's home.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            Path: The main checkout, shared by every running ticket (TKT-16), or the ticket's legacy worktree.
        """
        return self.find_home(top, ticket) or self.git.main_checkout(top)

    def checkout_of(self, top: Path) -> Path:
        """Return the checkout whose branch follows ``develop``: a ticket's own worktree, or the main checkout.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            Path: ``top`` when it is a worktree on ``feature/<ID>``, else the main checkout.
        """
        branch = self.git.current_branch(top)
        own = self.git.is_linked_worktree(top) and bool(self.TICKET_BRANCH.match(branch))
        self.logger.debug("%s on %s is a ticket's own worktree: %s.", top, branch, own)
        return top if own else self.git.main_checkout(top)

    def follows_develop(self, home: Path) -> bool:
        """Tell whether a checkout is on a branch the harness moves to ``develop``.

        Args:
            home (Path): The checkout.

        Returns:
            bool: True on the shared branch, or on ``feature/<ID>``.
        """
        branch = self.git.current_branch(home)
        self.logger.debug("%s is on %s.", home, branch)
        return branch == self.SHARED_BRANCH or bool(self.TICKET_BRANCH.match(branch))

    def tickets_root(self, top: Path) -> Path:
        """Return the folder of the tickets' own worktrees, beside the main checkout.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            Path: ``<repository>-tickets/``.
        """
        self.logger.debug("Tickets root: top %s.", top)
        main = self.git.main_checkout(top)
        return main.parent / f"{main.name}{self.TICKETS_SUFFIX}"

    def is_worker(self, top: Path) -> bool:
        """Tell whether a checkout is a worker worktree of the workflow.

        Args:
            top (Path): The checkout.

        Returns:
            bool: ``True`` for a linked worktree on a ``worktree-`` branch.
        """
        return self.git.is_linked_worktree(top) and self.git.current_branch(top).startswith(self.WORKTREE_BRANCH_PREFIX)

    def require_home(self, top: Path, ticket: str) -> Path:
        """Return the ticket's home, refusing a worker worktree.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.

        Returns:
            Path: The ticket's home.

        Raises:
            SETicketTreeError: When the command runs in a worker worktree, whose work is handed off, never integrated
                in place.
        """
        if self.is_worker(top):
            self.logger.error("Refused a worker worktree as the home of %s.", ticket)
            raise SETicketTreeError(
                "Run this command in the main checkout or the ticket's worktree, not in a worker worktree."
            )
        return self.home_of(top, ticket)
