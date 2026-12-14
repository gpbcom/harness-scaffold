from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.orchestrator.worktree.process.command.command import GitCommand
from hscaffold.orchestrator.worktree.process.command.factory.factory import GitCommandFactory
from hscaffold.registry.source.exception import SEPackSourceUnreachableError


class PackRepository:
    """Lists the versions of a pack source and fetches one of them, through Git.

    Attributes:
        EXECUTABLE (ClassVar[str]): The Git executable to run.
        TIMEOUT_S (ClassVar[int]): The time one Git invocation may take, in seconds.
        VERSION_PATTERN (ClassVar[str]): The tag names that are versions.
        executable (str): The Git executable in use.
        timeout_s (int): The time one Git invocation may take, in seconds.
        logger (Logger): The logger of the class.

    Notes:
        - **Git's output and the source URL are never logged.**
        - The person's own Git credentials and configuration are used, and no code of a pack runs.
    """

    EXECUTABLE: ClassVar[str] = "git"
    TIMEOUT_S: ClassVar[int] = 120
    VERSION_PATTERN: ClassVar[str] = r"^v?[0-9]+([.][0-9]+)*$"

    def __init__(
        self, executable: Optional[str] = None, timeout_s: Optional[int] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the repository reader.

        Args:
            executable (Optional[str]): The Git executable, ``git`` by default.
            timeout_s (Optional[int]): The time one invocation may take, ``TIMEOUT_S`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.executable = executable if executable else self.EXECUTABLE
        self.timeout_s = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _order(self, version: str) -> Tuple[int, ...]:
        """Return the sort key of a version.

        Args:
            version (str): A tag that matches ``VERSION_PATTERN``.

        Returns:
            Tuple[int, ...]: The dotted parts as numbers, a leading ``v`` ignored.
        """
        return tuple(int(part) for part in version.lstrip("v").split("."))

    def _parse(self, output: bytes) -> List[str]:
        """Read the version tags of a ``git ls-remote --tags --refs`` output.

        Args:
            output (bytes): Git's standard output.

        Returns:
            List[str]: The version tags, newest first.
        """
        prefix = "refs/tags/"
        names: List[str] = []
        for line in output.decode("utf-8", errors="replace").splitlines():
            reference = line.split("\t", 1)[-1].strip()
            if reference.startswith(prefix) and re.match(self.VERSION_PATTERN, reference[len(prefix) :]):
                names.append(reference[len(prefix) :])
        self.logger.debug("Kept %d version tags.", len(names))
        return sorted(set(names), key=lambda name: (self._order(name), name), reverse=True)

    async def _run(self, arguments: List[str], cwd: Path, what: str) -> GitCommand:
        """Run one Git invocation and return it, finished and successful.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            what (str): What is reached, named in the error, such as the source and the version.

        Returns:
            GitCommand: The command, with its ``exit_code``, ``stdout`` and ``stderr`` read.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run or exits non-zero.
        """
        self.logger.debug("Running git %s.", arguments[0])
        command = GitCommandFactory(self.executable, arguments, cwd, self.timeout_s).create()
        try:
            await command.execute()
        except SEWorktreeGitFailedError as error:
            self.logger.error("Git %s could not run.", arguments[0])
            raise SEPackSourceUnreachableError(
                f"Git could not run to reach {what}.",
                "Check that Git is installed and that the source answers, then try again.",
            ) from error
        if command.exit_code != 0:
            self.logger.error("Git %s exited with %s.", arguments[0], command.exit_code)
            raise SEPackSourceUnreachableError(
                f"Git cannot reach {what}.",
                "Check the source, the version and your Git credentials, then try again.",
            )
        return command

    ############################
    # Publicly Exposed Methods #
    ############################

    async def versions(self, source: str, cwd: Path) -> List[str]:
        """List the version tags of a source, newest first.

        Args:
            source (str): The Git source of the pack.
            cwd (Path): The folder Git runs in.

        Returns:
            List[str]: The tags that are versions, newest first, a leading ``v`` ignored when comparing.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run or exits non-zero.
        """
        command = await self._run(["ls-remote", "--tags", "--refs", source], cwd, f"the source {source}")
        found = self._parse(command.stdout)
        self.logger.info("Found %d versions.", len(found))
        return found

    async def clone(self, source: str, version: str, target: Path) -> None:
        """Clone one version of a source, without its history.

        Args:
            source (str): The Git source of the pack.
            version (str): The tag to fetch.
            target (Path): The folder to clone into, absent or empty.

        Raises:
            SEPackSourceUnreachableError: If Git cannot run or exits non-zero.
        """
        arguments = [
            "clone",
            "--quiet",
            "--depth",
            "1",
            "--branch",
            version,
            "--config",
            "core.autocrlf=false",
            "--",
            source,
            str(target),
        ]
        await self._run(arguments, target.parent, f"the version {version} of the source {source}")
        self.logger.info("Cloned version %s.", version)
