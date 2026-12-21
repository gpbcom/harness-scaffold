from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.board.branch.ticket.ticket import BranchTicket
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class DoneTickets:
    """The one definition of done of the start rule: merged on the development branch, or finished and approved.

    Attributes:
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        FINISHED_PUSH (ClassVar[str]): The push line of a finished ticket, in capitals.
        root (Path): The main checkout.
        development_branch (str): The development branch.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the class.
    """

    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    FINISHED_PUSH: ClassVar[str] = "APPROVED"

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
        self.root = root
        self.development_branch = development_branch
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _ref(self) -> Optional[str]:
        """Pick the reference to read the merged tickets from.

        Returns:
            Optional[str]: The origin branch, else the local one, else ``None``.

        Raises:
            SEGitError: When Git cannot run.
        """
        for candidate in (f"origin/{self.development_branch}", self.development_branch):
            code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", candidate], self.root)
            if code == 0:
                self.logger.debug("The merged tickets are read from %s.", candidate)
                return candidate
        self.logger.warning("The branch %s exists neither on origin nor locally.", self.development_branch)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def finished(self) -> Set[str]:
        """List the tickets whose plan push line is approved.

        Returns:
            Set[str]: Their IDs, empty when there is no tickets folder.
        """
        folder = self.root / self.TICKETS_FOLDER
        if not folder.is_dir():
            self.logger.debug("No tickets folder at %s.", folder)
            return set()
        found: Set[str] = set()
        for ticket in sorted(folder.iterdir()):
            if not (ticket / TicketPlanFile.FILE_NAME).is_file():
                continue
            try:
                push = TicketPlanFile(ticket).push()
            except SETicketPlanUnreadable as error:
                self.logger.warning("Skipping the unreadable plan of %s: %s", ticket.name, type(error).__name__)
                continue
            if push == self.FINISHED_PUSH:
                found.add(ticket.name)
        self.logger.info("%d tickets are finished.", len(found))
        return found

    async def merged(self) -> Set[str]:
        """List the tickets merged on the development branch.

        Returns:
            Set[str]: Their IDs, empty when the branch is unreadable.
        """
        try:
            ref = await self._ref()
            if ref is None:
                return set()
            output = await self.git.call(["log", "--format=%s", ref], self.root)
        except SEGitError as error:
            self.logger.warning("Cannot read the merged tickets: %s", type(error).__name__)
            return set()
        subjects: List[str] = output.splitlines()
        tickets = BranchTicket().done(subjects)
        self.logger.info("%d tickets are merged.", len(tickets))
        return tickets

    async def done(self) -> Set[str]:
        """List the done tickets, merged or finished.

        Returns:
            Set[str]: Their IDs.
        """
        return (await self.merged()) | self.finished()
