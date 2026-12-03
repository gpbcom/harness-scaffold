from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class WorkerLfs:
    """The Git LFS filter of a worker worktree, turned off when its images are pointers (TKT-5).

    Attributes:
        WORKER_LFS_OFF (Tuple[Tuple[str, str], ...]): The settings that turn the filter off, in the worktree's config.
        WORKTREE_CONFIG (str): The setting that gives each worktree a config of its own.
        LFS_FILES (str): The pathspec of the files stored in Git LFS.
        LFS_POINTER (bytes): How the pointer of an LFS file starts.
        OFF (str): What ``skip_lfs`` returns when it turned the filter off.
        KEPT (str): What it returns when the worktree keeps the filter.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - **A worker worktree runs no Git LFS filter.** Claude Code checks it out with the LFS files as pointers but
          leaves the repository's filter on, so every ``git status`` or ``git add`` that met a racily clean pointer ran
          ``git-lfs`` again, and ``start``'s reset to a newer commit downloaded the images it changed.
        - No task reads an image, and a pointer hashes to its own blob without the filter. Written in the worktree's
          own config (``extensions.worktreeConfig``), the setting never reaches the main checkout, and it goes with
          the worktree.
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
    OFF: ClassVar[str] = "off"
    KEPT: ClassVar[str] = "kept"

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the access to the filter.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def holds_only_lfs_pointers(self, top: Path) -> bool:
        """Tell whether every file of the worktree stored in Git LFS is checked out as its pointer.

        Args:
            top (Path): The worktree.

        Returns:
            bool: ``True`` when no LFS file is checked out as its content.
        """
        names = [name for name in self.git.command(top, "ls-files", "-z", "--", self.LFS_FILES)[1].split("\0") if name]
        for name in names:
            path = top / name
            if not path.is_file():
                continue
            with path.open("rb") as file:
                if file.read(len(self.LFS_POINTER)) != self.LFS_POINTER:
                    self.logger.debug("%s is checked out as its content.", name)
                    return False
        return True

    def skip_lfs(self, top: Path) -> str:
        """Turn the Git LFS filter off in this worker worktree only.

        Args:
            top (Path): The worker worktree.

        Returns:
            str: ``off``, or ``kept`` when the worktree holds images.

        Notes:
            A worktree whose LFS files were checked out as their content keeps the filter: without it, git would see
            every image as changed. Its index is refreshed without the filter, so that no later ``git status`` hashes
            a pointer again.
        """
        if not self.holds_only_lfs_pointers(top):
            self.logger.info("The worktree %s holds images: it keeps its Git LFS filter.", top)
            return self.KEPT
        if self.git.command(top, "config", "--type=bool", "--get", self.WORKTREE_CONFIG, check=False)[1] != "true":
            self.git.command(top, "config", self.WORKTREE_CONFIG, "true")
        for key, value in self.WORKER_LFS_OFF:
            self.git.command(top, "config", "--worktree", key, value)
        self.git.command(top, "update-index", "-q", "--refresh", check=False)
        self.logger.info("Turned the Git LFS filter off in %s.", top)
        return self.OFF
