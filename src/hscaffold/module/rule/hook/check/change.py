from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.orchestrator.worktree.process.process import GitProcess


class WorkerChange:
    """Finds the worker's linked worktree and the files it changed, through the orchestrator's Git.

    Attributes:
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the finder.

    Notes:
        - **No path is logged**, only counts.
    """

    def __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]:
        """Find the linked worktree a folder is in.

        Args:
            cwd (Path): A folder of the worker.

        Returns:
            Optional[Tuple[Path, Path]]: The resolved top and git dir, or ``None`` in a main checkout, outside
                Git, or when Git is missing or fails.
        """
        arguments = ["rev-parse", "--path-format=absolute", "--show-toplevel", "--absolute-git-dir", "--git-common-dir"]
        try:
            lines = (await self.git.call(arguments, cwd)).splitlines()
        except SEWorktreeGitFailedError:
            self.logger.warning("Git cannot tell whether the folder is a linked worktree.")
            return None
        if len(lines) != 3:
            self.logger.warning("Git answered %d lines instead of 3.", len(lines))
            return None
        top, git_dir, common = (Path(line).resolve() for line in lines)
        if git_dir == common:
            self.logger.debug("The folder is not in a linked worktree.")
            return None
        return top, git_dir

    async def changed_paths(self, top: Path) -> List[str]:
        """List the files the worker changed and did not delete.

        Args:
            top (Path): The top of the worker's worktree.

        Returns:
            List[str]: The sorted POSIX paths, relative to ``top``.
        """
        try:
            raw = await self.git.call(["status", "--porcelain", "-z", "--untracked-files=all"], top)
        except SEWorktreeGitFailedError:
            self.logger.warning("Git cannot list the changed files.")
            return []
        entries = raw.split("\0")
        paths = set()
        index = 0
        while index < len(entries):
            entry = entries[index]
            index += 1
            if len(entry) < 4:
                continue
            status, path = entry[:2], entry[3:]
            if status[0] in "RC":
                index += 1
            if "D" in status or not (top / path).is_file():
                continue
            paths.add(path)
        self.logger.debug("Found %d changed files.", len(paths))
        return sorted(paths)
