from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.file.lock.lock import FileLock


class HeavySlot:
    """One place among a few, taken to run a heavy gate, so that the machine is never saturated.

    Attributes:
        SLOTS_DEFAULT (ClassVar[int]): The number of slots when none is given.
        FILE_NAME (ClassVar[str]): The name of a slot's lock file, numbered from 1.
        folder (Path): The folder that holds one lock file per slot.
        slots (int): The number of slots.
        poll_interval_s (float): Seconds between two tries when waiting.
        logger (Logger): The logger of the slot.
        locks (List[FileLock]): One lock per slot.
        taken (Optional[FileLock]): The lock this instance holds, else ``None``.

    Notes:
        - **The system frees a slot when its holder dies**, because each slot is a ``FileLock``.
    """

    SLOTS_DEFAULT: ClassVar[int] = 2
    FILE_NAME: ClassVar[str] = "heavy-{number}.lock"

    def __init__(
        self,
        folder: Path,
        slots: int = 2,
        poll_interval_s: float = 2.0,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the slot without taking anything.

        Args:
            folder (Path): The folder that holds one lock file per slot.
            slots (int): The number of slots.
            poll_interval_s (float): Seconds between two tries when waiting.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.slots = slots
        self.poll_interval_s = poll_interval_s
        self.logger = logger if logger else getLogger(__name__)
        self.locks: List[FileLock] = [
            FileLock(folder / type(self).FILE_NAME.format(number=number)) for number in range(1, slots + 1)
        ]
        self.taken: Optional[FileLock] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def held(self) -> bool:
        """Tell whether this instance holds a slot.

        Returns:
            bool: ``True`` when it does.
        """
        return self.taken is not None

    def try_take(self) -> bool:
        """Take the first free slot without waiting.

        Returns:
            bool: ``True`` when this instance holds a slot.
        """
        if self.taken is not None:
            return True
        for lock in self.locks:
            if lock.try_acquire():
                self.taken = lock
                self.logger.info("Holding the heavy slot %s.", lock.path.name)
                return True
        self.logger.debug("No heavy slot is free among %d.", self.slots)
        return False

    def release(self) -> None:
        """Give the slot back, doing nothing when none is held."""
        if self.taken is None:
            return
        lock = self.taken
        self.taken = None
        lock.release()
        self.logger.info("Released the heavy slot %s.", lock.path.name)

    async def take(self) -> None:
        """Wait, without blocking the event loop, until a slot is held."""
        if self.try_take():
            return
        self.logger.info("Waiting for a heavy slot among %d.", self.slots)
        while not self.try_take():
            await asyncio.sleep(self.poll_interval_s)
