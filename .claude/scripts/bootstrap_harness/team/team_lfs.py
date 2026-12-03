from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.team.team_git import TeamGit


class TeamLfs:
    """The Git LFS filter of a worker worktree.

    Attributes:
        WORKER_LFS_OFF (Tuple[Tuple[str, str], ...]): The settings that turn the filter off.
        WORKTREE_CONFIG (str): The setting that gives each worktree its own configuration.
        LFS_FILES (str): The pathspec of the files stored in Git LFS.
        LFS_POINTER (bytes): The start of a Git LFS pointer.
        git (TeamGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        A worktree whose LFS files were checked out as their content keeps the filter: without it, git would see
        every image as changed (TKT-5).
    """

    WORKER_LFS_OFF: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("filter.lfs.smudge", ""),
        ("filter.lfs.clean", ""),
        ("filter.lfs.process", ""),
        ("filter.lfs.required", "false"),
    )
    WORKTREE_CONFIG: ClassVar[str] = "extensions.worktreeConfig"
    LFS_FILES: ClassVar[str] = ":(attr:filter=lfs)"
    LFS_POINTER: ClassVar[bytes] = b"version https://git-lfs.github.com/spec/"

    def __init__(self, git: Optional[TeamGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the filter.

        Args:
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TeamGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _holds_only_pointers(self, top: Path) -> bool:
        """Tell whether every file of the worktree stored in Git LFS is checked out as its pointer.

        Args:
            top (Path): The top of the worktree.

        Returns:
            bool: Whether no LFS file holds its content.
        """
        self.logger.debug("Tell whether every file of the worktree stored in Git LFS is checked out as its pointer.")
        names = [name for name in self.git.git(top, "ls-files", "-z", "--", self.LFS_FILES)[1].split("\0") if name]
        for name in names:
            path = top / name
            if not path.is_file():
                continue
            with path.open("rb") as file:
                if file.read(len(self.LFS_POINTER)) != self.LFS_POINTER:
                    return False
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def skip(self, top: Path) -> str:
        """Turn the Git LFS filter off in this worker worktree only.

        Args:
            top (Path): The top of the worktree.

        Returns:
            str: ``off``, or ``kept`` when the worktree holds images.
        """
        if not self._holds_only_pointers(top):
            self.logger.debug("The worktree %s holds LFS content: the filter is kept.", top)
            return "kept"
        if self.git.git(top, "config", "--type=bool", "--get", self.WORKTREE_CONFIG, check=False)[1] != "true":
            self.git.git(top, "config", self.WORKTREE_CONFIG, "true")
        for key, value in self.WORKER_LFS_OFF:
            self.git.git(top, "config", "--worktree", key, value)
        self.git.git(top, "update-index", "-q", "--refresh", check=False)
        self.logger.info("Turned the Git LFS filter off in %s.", top)
        return "off"
