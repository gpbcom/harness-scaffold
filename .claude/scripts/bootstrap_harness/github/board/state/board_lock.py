from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.load.slot_lock import SlotLock


class BoardLock(SlotLock):
    """The machine-wide lock of the board's writes: one ``board.py`` writes at a time (TKT-17).

    Attributes:
        LOCK_FILE (str): The lock of the board, the one slot of this lock.
        WHAT (str): What the lock is called in the messages.
        logger (Logger): Logger instance.

    Notes:
        - The lock is ``<git common dir>/erp/locks/board.lock``, a ``SlotLock`` of one slot, shared by every checkout
          and worktree of the repository.
        - ``board.py`` reads the cards' columns, writes on GitHub, then saves them: the sync that follows each merge
          runs beside the moves of the workflows, and without the lock the last one to save would lose the other's
          columns.
    """

    LOCK_FILE: ClassVar[str] = "board.lock"
    WHAT: ClassVar[str] = "board lock"

    def __init__(
        self,
        repository: Optional[CheckRepository] = None,
        folder: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the lock.

        Args:
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to a new one.
            folder (Optional[Path]): The folder of the lock file. Defaults to the locks folder of the checkout.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(repository, folder, None, logger if logger else getLogger(__name__))

    ############################
    # Internal Helpers Methods #
    ############################

    def _slot_names(self) -> List[str]:
        """Return the name of the one slot: the lock file.

        Returns:
            List[str]: ``board.lock``.
        """
        return [self.LOCK_FILE]
