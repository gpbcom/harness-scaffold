from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class WorktreeKeep:
    """The marks of the worktrees kept after a run because their task is not integrated.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a marker's name.
        folder (Path): The folder that holds the ticket's worktrees.
        ticket (str): The identifier of the ticket.
        logger (Logger): The logger of the marks.

    Notes:
        - A marker is an empty file beside the worktrees, named ``<ticket>-<task>.kept``.
        - It takes the folder path, not a ``WorktreeFolder``, so that the two modules do not import each other.
    """

    SUFFIX: ClassVar[str] = ".kept"

    def __init__(self, folder: Path, ticket: str, logger: Optional[Logger] = None) -> None:
        """Create the marks of one ticket.

        Args:
            folder (Path): The folder that holds the ticket's worktrees.
            ticket (str): The identifier of the ticket.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.ticket = ticket
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def marker(self, task: str) -> Path:
        """Return the marker file of one task.

        Args:
            task (str): The identifier of the task.

        Returns:
            Path: ``<ticket>-<task>.kept`` in the folder.
        """
        return self.folder / f"{self.ticket}-{task}{self.SUFFIX}"

    def keep(self, worktree: Worktree) -> Path:
        """Mark a worktree as kept.

        Args:
            worktree (Worktree): The worktree to keep.

        Returns:
            Path: The path of the worktree.
        """
        marker = self.marker(worktree.task)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.touch()
        self.logger.warning("Keeping the worktree %s of a task not integrated.", worktree.path)
        return worktree.path

    def release(self, task: str) -> None:
        """Remove the marker of one task, doing nothing when it is absent.

        Args:
            task (str): The identifier of the task.
        """
        self.marker(task).unlink(missing_ok=True)
        self.logger.debug("Released the marker of %s.", task)

    def is_kept(self, path: Path) -> bool:
        """Tell whether a path is the worktree of a task that is kept.

        Args:
            path (Path): The resolved path to judge.

        Returns:
            bool: ``True`` when it is ``<folder>/<ticket>-<task>`` and that task's marker exists.
        """
        prefix = f"{self.ticket}-"
        mine = path.parent == self.folder.resolve() and path.name.startswith(prefix)
        kept = mine and self.marker(path.name[len(prefix) :]).is_file()
        self.logger.debug("The path %s is kept: %s.", path, kept)
        return kept

    def kept(self) -> List[Path]:
        """List the kept worktrees that still exist.

        Returns:
            List[Path]: The sorted, resolved paths whose marker and folder both exist.
        """
        if not self.folder.is_dir():
            return []
        prefix = f"{self.ticket}-"
        found = [
            child.resolve()
            for child in self.folder.iterdir()
            if child.is_dir() and child.name.startswith(prefix) and self.marker(child.name[len(prefix) :]).is_file()
        ]
        self.logger.debug("%d worktrees are kept in %s.", len(found), self.folder)
        return sorted(found)
