from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder


class RoundWorktrees:
    """The task worktrees a fix round leaves beside the main checkout (UC-F6-09, BR-F5-04).

    Attributes:
        root (Path): The main checkout.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the class.

    Notes:
        - A worktree kept because its task is not integrated stays, so that its work is not lost.
    """

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the cleaner.

        Args:
            root (Path): The main checkout.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def remove(self, ticket_id: str) -> List[Path]:
        """Remove the task worktrees of a ticket.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            List[Path]: The resolved, sorted paths of the worktrees removed, empty when there is none.

        Raises:
            SEGitError: When Git fails.
            OSError: When a folder cannot be removed.
        """
        folder = WorktreeFolder(self.root, ticket_id)
        folder.git = self.git
        before = await folder.paths()
        await folder.remove_all()
        left = set(await folder.paths())
        removed = [path for path in before if path not in left]
        self.logger.info("Removed %d worktrees of %s after the round.", len(removed), ticket_id)
        return removed
