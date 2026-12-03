from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.load.slot_lock import SlotLock


class SyncLock(SlotLock):
    """The machine-wide lock of ``tickets.py sync``: one sync of the branches at a time (TKT-25).

    Attributes:
        LOCK_FILE (str): The lock of the sync, the one slot of this lock.
        WHAT (str): What the lock is called in the messages.
        logger (Logger): Logger instance.

    Notes:
        - The lock is ``<git common dir>/erp/locks/sync.lock``, a ``SlotLock`` of one slot, shared by every checkout
          and worktree of the repository.
        - Every session start starts a sync (``.claude/hooks/session/sync_branches.py``): a sync that finds the lock
          held does nothing and ends at once, since the sync that holds it does the same work.
    """

    LOCK_FILE: ClassVar[str] = "sync.lock"
    WHAT: ClassVar[str] = "branch sync lock"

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
            List[str]: ``sync.lock``.
        """
        return [self.LOCK_FILE]
