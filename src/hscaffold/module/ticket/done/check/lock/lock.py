from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


class EndToEndLock:
    """The one lock of the repository that lets a single end-to-end step run at a time (UC-F5-05).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the lock file.
        poll_interval_s (float): Seconds between two tries when waiting.
        logger (Logger): The logger of the lock.
        lock (FileLock): The lock on the file.

    Notes:
        - **It is always taken after a heavy slot**, so two holders can never wait on each other.
        - **The system frees the lock when its holder dies**, because it is a ``FileLock``.
    """

    FILE_NAME: ClassVar[str] = "end-to-end.lock"

    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None:
        """Create the lock without taking anything.

        Args:
            folder (Path): The folder that holds the lock file, the one of the heavy slots.
            poll_interval_s (float): Seconds between two tries when waiting.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.poll_interval_s = poll_interval_s
        self.logger = logger if logger else getLogger(__name__)
        self.lock = FileLock(folder / type(self).FILE_NAME)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def held(self) -> bool:
        """Tell whether this instance holds the lock.

        Returns:
            bool: ``True`` when it does.
        """
        return self.lock.held

    def try_take(self) -> bool:
        """Take the lock without waiting.

        Returns:
            bool: ``True`` when this instance holds the lock.
        """
        taken = self.lock.try_acquire()
        self.logger.debug("The end-to-end lock is %s.", "held" if taken else "held by another holder")
        return taken

    def release(self) -> None:
        """Give the lock back, doing nothing when it is not held."""
        if not self.held:
            return
        self.lock.release()
        self.logger.info("Released the end-to-end lock.")

    async def take(self, slot: HeavySlot) -> None:
        """Wait, without blocking the event loop, for a heavy slot first and then for the lock.

        Args:
            slot (HeavySlot): The heavy slot, taken when it is not held yet.
        """
        if not slot.held:
            await slot.take()
        if self.try_take():
            return
        self.logger.info("Waiting for the end-to-end lock.")
        while not self.try_take():
            await asyncio.sleep(self.poll_interval_s)
