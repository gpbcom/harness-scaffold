from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.review.diff.diff import ReviewDiff


class TicketDiff:
    """The diff of one ticket's own files that the person reads before approving the push (UC-F5-07).

    Attributes:
        root (Path): The checkout the command runs in.
        console (TerminalConsole): The console the diff is printed to.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the diff.

    Notes:
        - **It never stages, commits or changes the tree**: it only reads the plan and the diff.
        - **The content of the diff is never logged.**
    """

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the diff of a ticket.

        Args:
            root (Path): The checkout the command runs in.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def text(self, ticket_id: str) -> str:
        """Give the diff of the ticket's own files.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            str: The tracked changes against ``HEAD``, then each new untracked own file in full, or
            ``ReviewDiff.NO_CHANGE`` when there is none.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanUnreadable: When the plan cannot be read.
            SEGitError: When Git fails.
        """
        identifier = TicketFlow(self.root, self.console).ticket_id(ticket_id)
        own_files = DoneCheck(self.root, self.console).own_files(identifier)
        diff = await ReviewDiff(self.root, self.git).text(own_files)
        self.logger.info("Read the diff of %s over %d own paths.", identifier, len(own_files))
        return diff

    async def show(self, ticket_id: str) -> ExitCode:
        """Print the diff of the ticket's own files.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            ExitCode: ``SUCCESS`` once the diff is printed.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanUnreadable: When the plan cannot be read.
            SEGitError: When Git fails.
        """
        self.console.write(await self.text(ticket_id))
        self.logger.info("Printed the diff of a ticket.")
        return ExitCode.SUCCESS
