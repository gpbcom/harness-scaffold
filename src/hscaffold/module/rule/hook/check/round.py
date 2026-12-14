from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional


class FixRound:
    """Counts the fix rounds of one worker, in a file of its git dir.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the counter file in the git dir.
        git_dir (Path): The git dir of the worker's linked worktree.
        logger (Logger): The logger of the counter.

    Notes:
        - The counter is a decimal number in UTF-8, and an unreadable file counts as zero.
    """

    FILE_NAME: ClassVar[str] = "hscaffold-check-touched-rounds"

    def __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None:
        """Create the counter.

        Args:
            git_dir (Path): The git dir of the worker's linked worktree.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.git_dir = git_dir
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def count(self) -> int:
        """Read the number of rounds already returned to the worker.

        Returns:
            int: The count, zero when the file is missing or unreadable.
        """
        try:
            value = int((self.git_dir / self.FILE_NAME).read_text(encoding="utf-8").strip())
        except FileNotFoundError:
            self.logger.debug("No fix round counted yet.")
            return 0
        except (OSError, ValueError):
            self.logger.warning("The fix round file is unreadable, counting zero.")
            return 0
        return max(value, 0)

    def advance(self) -> int:
        """Count one more round.

        Returns:
            int: The new count.
        """
        value = self.count() + 1
        try:
            (self.git_dir / self.FILE_NAME).write_text(str(value), encoding="utf-8")
        except OSError:
            self.logger.warning("The fix round file cannot be written.")
        self.logger.debug("Fix round %d.", value)
        return value

    def reset(self) -> None:
        """Remove the counter file."""
        try:
            (self.git_dir / self.FILE_NAME).unlink(missing_ok=True)
        except OSError:
            self.logger.warning("The fix round file cannot be removed.")
            return
        self.logger.debug("Fix rounds reset.")
