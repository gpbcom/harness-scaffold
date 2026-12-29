from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.module.board.branch.ticket.ticket import BranchTicket


class MergeHistory:
    """The tickets merged on the development branch and the day of the last one, read from Git (REQ-T04-12).

    Attributes:
        root (Path): The main checkout.
        development_branch (str): The development branch.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the class.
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
                self.logger.debug("The merge history is read from %s.", candidate)
                return candidate
        self.logger.warning("The branch %s exists neither on origin nor locally.", self.development_branch)
        return None

    async def _log(self) -> List[str]:
        """Read the day and the subject of every commit of the development branch.

        Returns:
            List[str]: One line per commit, the day and the subject split by a tab, empty when unreadable.
        """
        try:
            ref = await self._ref()
            if ref is None:
                return []
            output = await self.git.call(["log", "--format=%cd%x09%s", "--date=short", ref, "--"], self.root)
        except SEGitError as error:
            self.logger.warning("Cannot read the merge history: %s.", type(error).__name__)
            return []
        lines = [line for line in output.split("\n") if "\t" in line]
        self.logger.debug("Read %d commits.", len(lines))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    async def merged(self) -> MergedTickets:
        """List the merged tickets and the day the schedule starts.

        Returns:
            MergedTickets: The tickets, and the day of the newest commit naming one, else of the newest commit, else
            today.
        """
        reader = BranchTicket()
        tickets: Set[str] = set()
        days: List[date] = []
        ticket_days: List[date] = []
        for line in await self._log():
            day_text, subject = line.split("\t", 1)
            day = date.fromisoformat(day_text)
            days.append(day)
            named = reader.done([subject])
            if named:
                tickets.update(named)
                ticket_days.append(day)
        as_of = max(ticket_days or days, default=date.today())
        self.logger.info("%d tickets are merged, as of %s.", len(tickets), as_of)
        return MergedTickets(tickets=sorted(tickets), as_of=as_of)
