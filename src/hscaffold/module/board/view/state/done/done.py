from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Set

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class BoardDoneTickets(DoneTickets):
    """The done tickets of one run of the board, read once and then shared (NFR-PERF-06).

    Attributes:
        merged_tickets (Optional[Set[str]]): The merged tickets, ``None`` until first read.
        finished_tickets (Optional[Set[str]]): The finished tickets, ``None`` until first read.
        logger (Logger): The logger of the class.

    Notes:
        - One instance serves one run of the board: a later change of the repository is not seen.
    """

    def __init__(
        self,
        root: Path,
        development_branch: str,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The main checkout.
            development_branch (str): The development branch.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, development_branch, git)
        self.merged_tickets: Optional[Set[str]] = None
        self.finished_tickets: Optional[Set[str]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def finished(self) -> Set[str]:
        """List the tickets whose plan push line is approved, reading the plans the first time only.

        Returns:
            Set[str]: Their IDs.
        """
        if self.finished_tickets is None:
            self.finished_tickets = super().finished()
            self.logger.debug("Kept %d finished tickets for this run.", len(self.finished_tickets))
        return set(self.finished_tickets)

    async def merged(self) -> Set[str]:
        """List the tickets merged on the development branch, asking Git the first time only.

        Returns:
            Set[str]: Their IDs.
        """
        if self.merged_tickets is None:
            self.merged_tickets = await super().merged()
            self.logger.debug("Kept %d merged tickets for this run.", len(self.merged_tickets))
        return set(self.merged_tickets)
