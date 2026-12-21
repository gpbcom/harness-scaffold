from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState


class TicketRunRecord:
    """Read from the run journal whether a ticket's run started or is complete.

    Attributes:
        root (Path): The main checkout.
        logger (Logger): The logger of the class.
    """

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The main checkout.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _recorder(self, ticket_id: str) -> Optional[JournalRecorder]:
        """Build the recorder of a ticket, where ``TicketRun.initialize`` puts it.

        Args:
            ticket_id (str): The ticket.

        Returns:
            Optional[JournalRecorder]: The recorder, or ``None`` when the root is no Git checkout.
        """
        try:
            pending = await HandoffFile(self.root, ticket_id).folder()
        except SEGitError as error:
            self.logger.debug("%s is no Git checkout: %s", self.root, type(error).__name__)
            return None
        return JournalRecorder(pending.parent.parent.parent, ticket_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def started(self, ticket_id: str) -> bool:
        """Tell whether the run of a ticket has a journal.

        Args:
            ticket_id (str): The ticket.

        Returns:
            bool: ``True`` when the journal exists.
        """
        recorder = await self._recorder(ticket_id)
        started = recorder is not None and recorder.exists()
        self.logger.debug("The run of %s started: %s.", ticket_id, started)
        return started

    async def complete(self, ticket_id: str) -> bool:
        """Tell whether every task of a ticket's run is integrated.

        Args:
            ticket_id (str): The ticket.

        Returns:
            bool: ``True`` when the journal holds tasks and all are integrated.
        """
        recorder = await self._recorder(ticket_id)
        if recorder is None:
            return False
        try:
            journal = recorder.journal()
        except SEJournalUnreadable as error:
            self.logger.warning("The journal of %s is unreadable: %s", ticket_id, type(error).__name__)
            return False
        if journal is None or not journal.tasks:
            return False
        complete = all(task.state == JournalTaskState.INTEGRATED for task in journal.tasks)
        self.logger.debug("The run of %s is complete: %s.", ticket_id, complete)
        return complete
