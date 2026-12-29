from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.scratch.empty.empty import EmptyFolder
from hscaffold.engine.orchestrator.worktree.scratch.scratch import ScratchSpace
from hscaffold.engine.orchestrator.worktree.scratch.tree.tree import ThrowawayWorktree
from hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated import UnisolatedFolder


class ScratchChoice:
    """Give a one-off agent call the throwaway area its kind's tools call for.

    Attributes:
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the choice.

    Notes:
        - The area is only built, never prepared: the caller prepares, verifies and disposes of it.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the choice of areas.

        Args:
            logger (Optional[Logger]): The logger, this module's by default.
        """
        self.git: GitProcess = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def for_no_tools(self, project: Path) -> ScratchSpace:
        """Give the area of a call whose kind has no tools.

        Args:
            project (Path): The project folder.

        Returns:
            ScratchSpace: An empty folder, not prepared.
        """
        self.logger.debug("A call with no tools in %s gets an empty folder.", project)
        return EmptyFolder(project)

    async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace:
        """Give the area of a call whose kind only reads.

        Args:
            project (Path): The project folder.
            folder (Optional[Path]): The folder the agent works in, relative to the project or absolute inside it.

        Returns:
            ScratchSpace: A throwaway worktree in a Git checkout, else the project folder unisolated, not prepared.
        """
        try:
            exit_code, _ = await self.git.probe(["rev-parse", "--show-toplevel"], project)
        except SEGitError as error:
            self.logger.warning("Git cannot run in %s, so the call is not isolated: %s.", project, type(error).__name__)
            return UnisolatedFolder(project, folder)
        if exit_code != 0:
            self.logger.debug("The project %s is in no Git checkout, so its folder is used as it is.", project)
            return UnisolatedFolder(project, folder)
        self.logger.debug("A read-only call in %s gets a throwaway worktree.", project)
        return ThrowawayWorktree(project, folder)
