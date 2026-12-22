from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.done_definition import DoneDefinition


class DoneHistory:
    """The tickets that are done, whose documents are history the stop hook never judges again (TKT-13, TKT-23).

    Attributes:
        notes (List[str]): The notes for the person, in the order they arise: the hook prints them on stderr.
        git (TicketGit): Runs git.
        done (DoneDefinition): The definition of done (TKT-23).
        logger (Logger): Logger instance.
        _known (Dict[Tuple[Path, str], bool]): Whether each ticket already judged is done, by worktree and ticket.

    Notes:
        - **Done is read from ``DoneDefinition.done_tickets()``, never decided here** (TKT-23): merged on
          ``origin/develop``, or its issue closed on GitHub, from the main checkout, whose ``.claude/github.json``
          is the board's own.
        - **When done cannot be read** (no git, no main checkout, an unreadable ``.claude/github.json``), no ticket
          counts as done: the hook checks the plan as before, the conservative choice, and notes why.
        - A plan left unchecked is noted too, so that the person sees why no check ran on it.
        - Each ticket is judged once per hook run, as ``plan_commands`` is called more than once, and alone
          (``among``): GitHub is asked only for a ticket that is not merged and has an issue.
    """

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        done: Optional[DoneDefinition] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the done tickets.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the hook.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            done (Optional[DoneDefinition]): The definition of done. Defaults to one on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.done = done if done else DoneDefinition(self.git)
        self.logger = logger if logger else getLogger(__name__)
        self._known: Dict[Tuple[Path, str], bool] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, top: Path, ticket: str) -> bool:
        """Read whether a ticket is done, from the main checkout of ``top``.

        Args:
            top (Path): The worker's worktree.
            ticket (str): The ticket ID.

        Returns:
            bool: ``True`` when it is done, ``False`` when it is not or done cannot be read.
        """
        try:
            main = self.git.main_checkout(top)
            done = self.done.done_tickets(main, among={ticket})
        except (SETicketTreeError, OSError, ValueError) as error:
            self.logger.warning("Whether %s is done is unknown (%s): it is checked.", ticket, type(error).__name__)
            self.notes.append(f"note: whether {ticket} is done is unknown ({type(error).__name__}): it is checked.")
            return False
        if ticket not in done:
            return False
        self.logger.info("%s is done (%s): its documents are history, never checked again.", ticket, done[ticket])
        self.notes.append(f"note: {ticket} is done ({done[ticket]}): its plan is history and is not checked.")
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_done(self, top: Path, ticket: str) -> bool:
        """Tell whether a ticket is done, so that its documents are history.

        Args:
            top (Path): The worker's worktree.
            ticket (str): The ticket ID.

        Returns:
            bool: ``True`` when ``done_tickets()`` counts it done; ``False`` when it is not, or done cannot be read.
        """
        key = (top, ticket)
        if key not in self._known:
            self._known[key] = self._read(top, ticket)
        self.logger.debug("The ticket %s is done: %s.", ticket, self._known[key])
        return self._known[key]
