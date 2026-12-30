from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.board.branch.ticket.ticket import BranchTicket


class StartCheckout:
    """Tell which merged prerequisites a checkout lacks (BR-F5-16).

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
        """Create the check.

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
        """Pick the reference to read the merge commits from.

        Returns:
            Optional[str]: The origin branch, else the local one, else ``None``.

        Raises:
            SEGitError: When Git cannot run.
        """
        for candidate in (f"origin/{self.development_branch}", self.development_branch):
            code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", candidate], self.root)
            if code == 0:
                self.logger.debug("The merge commits are read from %s.", candidate)
                return candidate
        self.logger.warning("The branch %s exists neither on origin nor locally.", self.development_branch)
        return None

    async def _merge_commits(self) -> Dict[str, str]:
        """Read the merge commit of every ticket the development branch names.

        Returns:
            Dict[str, str]: The full SHA of the newest commit of each ticket, by ticket ID, empty when the branch is
            unreadable.
        """
        try:
            ref = await self._ref()
            if ref is None:
                return {}
            output = await self.git.call(["log", "--format=%H %s", ref], self.root)
        except SEGitError as error:
            self.logger.warning("Cannot read the merge commits: %s", type(error).__name__)
            return {}
        reader = BranchTicket()
        commits: Dict[str, str] = {}
        for line in output.splitlines():
            sha, _, subject = line.partition(" ")
            ticket = reader.of_subject(subject)
            if ticket:
                commits.setdefault(ticket, sha)
        self.logger.debug("%d tickets have a merge commit.", len(commits))
        return commits

    ############################
    # Publicly Exposed Methods #
    ############################

    async def merge_commit(self, ticket_id: str) -> Optional[str]:
        """Find the merge commit of a ticket on the development branch.

        Args:
            ticket_id (str): The ticket ID.

        Returns:
            Optional[str]: The full SHA of the newest commit whose subject names the ticket, ``None`` when there is
            none or Git fails.
        """
        sha = (await self._merge_commits()).get(ticket_id)
        self.logger.debug("The merge commit of %s is %s.", ticket_id, sha)
        return sha

    async def missing(self, prerequisites: Sequence[str], folder: Path) -> List[str]:
        """List the merged prerequisites that the checkout of a folder does not hold.

        Args:
            prerequisites (Sequence[str]): The IDs of the prerequisite tickets.
            folder (Path): The folder whose ``HEAD`` is checked.

        Returns:
            List[str]: The sorted IDs whose merge commit is not an ancestor of ``HEAD``, empty when the folder is no
            Git checkout or Git fails.

        Notes:
            - A prerequisite with no merge commit is never missing.
        """
        if not prerequisites:
            self.logger.debug("No prerequisite to look for in %s.", folder)
            return []
        missing: List[str] = []
        try:
            code, _ = await self.git.probe(["rev-parse", "--git-dir"], folder)
            if code != 0:
                self.logger.warning("The folder %s is no Git checkout.", folder)
                return []
            commits = await self._merge_commits()
            for ticket in sorted(set(prerequisites) & commits.keys()):
                code, _ = await self.git.probe(["merge-base", "--is-ancestor", commits[ticket], "HEAD"], folder)
                if code != 0:
                    missing.append(ticket)
        except SEGitError as error:
            self.logger.warning("Cannot check the checkout %s: %s", folder, type(error).__name__)
            return []
        self.logger.info("%d merged prerequisites are missing from %s.", len(missing), folder)
        return missing
