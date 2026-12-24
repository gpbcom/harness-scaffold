from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord


class BoardRunRecord(TicketRunRecord):
    """The run record of one run of the board, which asks Git for the journal folder once (NFR-PERF-06).

    Attributes:
        located (bool): Whether Git has been asked.
        git_folder (Optional[Path]): The common Git folder, ``None`` before the first read or without a checkout.
        logger (Logger): The logger of the class.
    """

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The main checkout.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root)
        self.located = False
        self.git_folder: Optional[Path] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _recorder(self, ticket_id: str) -> Optional[JournalRecorder]:
        """Build the recorder of a ticket from the common Git folder, found once for every ticket.

        Args:
            ticket_id (str): The ticket.

        Returns:
            Optional[JournalRecorder]: The recorder, or ``None`` when the root is no Git checkout.
        """
        if not self.located:
            try:
                pending = await HandoffFile(self.root, ticket_id).folder()
                self.git_folder = pending.parent.parent.parent
            except SEGitError as error:
                self.logger.debug("%s is no Git checkout: %s", self.root, type(error).__name__)
            self.located = True
        return JournalRecorder(self.git_folder, ticket_id) if self.git_folder else None
