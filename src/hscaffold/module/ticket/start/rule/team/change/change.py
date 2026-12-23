from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest


class PullRequestChanges:
    """The files an open pull request changes, read with Git from the person's own clone.

    Attributes:
        REMOTE (ClassVar[str]): The remote the branches of a pull request are fetched from.
        GIT_EXECUTABLE (ClassVar[str]): The Git executable to run.
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git invocation may take, in seconds.
        root (Path): The folder of the person's clone.
        logger (Logger): Logger instance.

    Notes:
        - A read moves only the remote-tracking references of the head and the base: no local branch and no file of
          the clone changes.
        - **A pull request that cannot be read gives ``None``, never an empty list**, so that a caller can tell it
          from a head that changes nothing.
    """

    REMOTE: ClassVar[str] = "origin"
    GIT_EXECUTABLE: ClassVar[str] = "git"
    GIT_TIMEOUT_S: ClassVar[int] = 120

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The folder of the person's clone.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _git(self, number: int, arguments: List[str]) -> Optional[bytes]:
        """Run one Git invocation in the clone.

        Args:
            number (int): The number of the pull request being read, for the logs.
            arguments (List[str]): The arguments given to Git.

        Returns:
            Optional[bytes]: The standard output, or ``None`` when Git cannot start, times out or exits non-zero.
        """
        command = GitCommandFactory(self.GIT_EXECUTABLE, arguments, self.root, self.GIT_TIMEOUT_S).create()
        self.logger.debug("Running git %s for pull request %d.", arguments[0], number)
        try:
            await command.execute()
        except SEGitError:
            self.logger.warning("Cannot run Git to read the changed files of pull request %d.", number)
            return None
        if command.exit_code != 0:
            self.logger.warning("Git could not read the changed files of pull request %d.", number)
            return None
        return command.stdout

    ############################
    # Publicly Exposed Methods #
    ############################

    async def files(self, request: PullRequest) -> Optional[List[str]]:
        """List the files the head of a pull request changes since it left its base.

        Args:
            request (PullRequest): The open pull request to read.

        Returns:
            Optional[List[str]]: The changed paths, in POSIX form, unique and sorted, empty when the head changes
            nothing, or ``None`` when Git cannot read them.
        """
        fetch = ["fetch", "--quiet", "--no-tags", self.REMOTE]
        fetch += [
            f"+refs/heads/{branch}:refs/remotes/{self.REMOTE}/{branch}" for branch in (request.base, request.head)
        ]
        if await self._git(request.number, fetch) is None:
            return None
        span = f"{self.REMOTE}/{request.base}...{self.REMOTE}/{request.head}"
        output = await self._git(request.number, ["diff", "--name-only", span])
        if output is None:
            return None
        lines = output.decode("utf-8", errors="replace").splitlines()
        paths = sorted({line.strip() for line in lines if line.strip()})
        self.logger.debug("Pull request %d changes %d files.", request.number, len(paths))
        return paths
