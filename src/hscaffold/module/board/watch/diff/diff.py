from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError


class PullRequestFiles:
    """Read the files a pull request changes, from the local repository.

    Attributes:
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git call may take, in seconds.
        REMOTE (ClassVar[str]): The remote whose base branch is preferred.
        executable (str): The Git executable to run.
        root (Path): A folder of the repository.
        logger (Logger): The logger of the reader.

    Notes:
        - It never fetches and never changes the repository.
        - The base and the head come from the git host: they follow ``--end-of-options``, so neither is read as an
          option.
    """

    GIT_TIMEOUT_S: ClassVar[int] = 60
    REMOTE: ClassVar[str] = "origin"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): A folder of the repository.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.executable = "git"
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _output(self, arguments: List[str]) -> Optional[str]:
        """Run Git once.

        Args:
            arguments (List[str]): The arguments given to Git.

        Returns:
            Optional[str]: The standard output, ``None`` when Git cannot run or exits with an error.
        """
        command = GitCommandFactory(self.executable, arguments, self.root, self.GIT_TIMEOUT_S).create()
        try:
            await command.execute()
        except SEGitError as error:
            self.logger.debug("Git %s could not run: %s.", command.sub_command, type(error).__name__)
            return None
        if command.exit_code != 0:
            self.logger.debug("Git %s exited with %s.", command.sub_command, command.exit_code)
            return None
        return command.stdout.decode("utf-8", errors="replace")

    async def _base_ref(self, base: str) -> str:
        """Choose the reference of the base branch.

        Args:
            base (str): The name of the base branch.

        Returns:
            str: The remote-tracking reference when it exists, else the name itself.
        """
        remote = f"refs/remotes/{self.REMOTE}/{base}"
        found = await self._output(["rev-parse", "--verify", "--quiet", f"{remote}^{{commit}}"])
        reference = remote if found is not None else base
        self.logger.debug("The base of the diff is %s.", reference)
        return reference

    ############################
    # Publicly Exposed Methods #
    ############################

    async def changed(self, base: str, head_sha: Optional[str]) -> Optional[List[str]]:
        """List the files changed between the base branch and the head of a pull request.

        Args:
            base (str): The name of the base branch.
            head_sha (Optional[str]): The head commit, ``None`` when the host gives none.

        Returns:
            Optional[List[str]]: The sorted POSIX paths changed since the head left its base, ``None`` when they
            cannot be read.
        """
        if head_sha is None:
            self.logger.warning("No head commit: the diff against %s cannot be read.", base)
            return None
        reference = await self._base_ref(base)
        text = await self._output(
            ["diff", "--name-only", "--no-relative", "-z", "--end-of-options", f"{reference}...{head_sha}", "--"]
        )
        if text is None:
            self.logger.warning("Git cannot give the diff against %s.", base)
            return None
        files = sorted(path for path in text.split("\0") if path)
        self.logger.info("Read %d changed files against %s.", len(files), reference)
        return files
