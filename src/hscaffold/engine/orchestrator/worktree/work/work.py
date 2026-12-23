from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class WorktreeWork:
    """What a worker did in its worktree, for the brief of its retry.

    Attributes:
        NONE (ClassVar[str]): The summary of a worktree with no change.
        KINDS (ClassVar[Dict[str, str]]): The kind of change for each Git status letter.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the summary.

    Notes:
        - **Nothing is committed, staged or moved: the HEAD and the index of the worktree stay as they were.**
        - Only paths are read, never the contents of a file.
    """

    NONE: ClassVar[str] = "No change yet."
    KINDS: ClassVar[Dict[str, str]] = {"A": "added", "D": "deleted"}

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the summary.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.git = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def summary(self, worktree: Worktree) -> str:
        """Describe the files added, modified or deleted since the worktree's base tree.

        Args:
            worktree (Worktree): The worktree to read.

        Returns:
            str: One line ``<kind> <path>`` per file sorted by path, or ``NONE`` when nothing changed.

        Raises:
            SEGitError: If Git fails.
        """
        changes: Dict[str, str] = {}
        text = await self.git.call_bytes(
            ["diff", "--name-status", "--no-renames", "-z", worktree.base_tree], worktree.path
        )
        fields = [field.decode("utf-8", errors="surrogateescape") for field in text.split(b"\0") if field]
        for status, name in zip(fields[0::2], fields[1::2], strict=True):
            changes[name] = self.KINDS.get(status[0], "modified")
        raw = await self.git.call_bytes(["ls-files", "--others", "--exclude-standard", "-z"], worktree.path)
        for field in raw.split(b"\0"):
            if field:
                changes[field.decode("utf-8", errors="surrogateescape")] = "added"
        self.logger.debug("The worktree %s has %d changed files.", worktree.path, len(changes))
        if not changes:
            return self.NONE
        return "\n".join(f"{changes[name]} {name}" for name in sorted(changes))
