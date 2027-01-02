from __future__ import annotations

# Standard library imports
import asyncio
import os
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional

# First-party imports
from hscaffold.core.file.lock.lock import FileLock


class HeavySlot:
    """One place among a few, taken to run a heavy gate, so that the machine is never saturated.

    Attributes:
        SLOTS_DEFAULT (ClassVar[int]): The number of slots when none is given.
        FILE_NAME (ClassVar[str]): The name of a slot's lock file, numbered from 1.
        ENVIRONMENT_KEY (ClassVar[str]): The environment variable that tells a child process its parent holds a slot.
        folder (Path): The folder that holds one lock file per slot.
        slots (int): The number of slots.
        poll_interval_s (float): Seconds between two tries when waiting.
        logger (Logger): The logger of the slot.
        inherited (str): The value of the parent's slot variable, empty when no parent holds a slot.
        parent_held (bool): ``True`` when a parent process holds a slot for this one.
        locks (List[FileLock]): One lock per slot.
        taken (Optional[FileLock]): The lock this instance holds, else ``None``.
        waited_s (float): Seconds the last ``take`` or ``take_within`` waited, ``0.0`` when it did not wait.

    Notes:
        - **The system frees a slot when its holder dies**, because each slot is a ``FileLock``.
        - **A child of a holder never waits for a slot:** where the variable is set, the slot counts as held and
          takes and releases nothing.
    """

    SLOTS_DEFAULT: ClassVar[int] = 2
    FILE_NAME: ClassVar[str] = "heavy-{number}.lock"
    ENVIRONMENT_KEY: ClassVar[str] = "HSCAFFOLD_HEAVY_SLOT"

    def __init__(
        self,
        folder: Path,
        slots: int = 2,
        poll_interval_s: float = 2.0,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the slot without taking anything.

        Args:
            folder (Path): The folder that holds one lock file per slot.
            slots (int): The number of slots.
            poll_interval_s (float): Seconds between two tries when waiting.
            environment (Optional[Mapping[str, str]]): The environment that says whether a parent holds a slot,
                ``os.environ`` when ``None``.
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
        self.waited_s: float = 0.0
        variables = os.environ if environment is None else environment
        self.inherited: str = variables.get(type(self).ENVIRONMENT_KEY, "")
        self.parent_held: bool = bool(self.inherited)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def held(self) -> bool:
        """Tell whether this instance, or its parent, holds a slot.

        Returns:
            bool: ``True`` when one of them does.
        """
        return self.parent_held or self.taken is not None

    def try_take(self) -> bool:
        """Take the first free slot without waiting.

        Returns:
            bool: ``True`` when this instance, or its parent, holds a slot.
        """
        if self.held:
            return True
        for lock in self.locks:
            if lock.try_acquire():
                self.taken = lock
                self.logger.info("Holding the heavy slot %s.", lock.path.name)
                return True
        self.logger.debug("No heavy slot is free among %d.", self.slots)
        return False

    def release(self) -> None:
        """Give the slot back, doing nothing when this instance took none."""
        if self.taken is None:
            return
        lock = self.taken
        self.taken = None
        lock.release()
        self.logger.info("Released the heavy slot %s.", lock.path.name)

    def apply(self, environment: Dict[str, str]) -> None:
        """Tell a child process that a slot is held for it, doing nothing when none is.

        Args:
            environment (Dict[str, str]): The environment of the child, changed in place.
        """
        value = str(self.taken.path) if self.taken is not None else self.inherited
        if not value:
            self.logger.debug("No heavy slot is held, so the child process is told of none.")
            return
        environment[type(self).ENVIRONMENT_KEY] = value
        self.logger.debug("The child process is told that a heavy slot is held.")

    async def take(self) -> None:
        """Wait, without blocking the event loop, until a slot is held."""
        self.waited_s = 0.0
        if self.try_take():
            return
        self.logger.info("Waiting for a heavy slot among %d.", self.slots)
        started_s = time.monotonic()
        while not self.try_take():
            await asyncio.sleep(self.poll_interval_s)
        self.waited_s = time.monotonic() - started_s
        self.logger.debug("Waited %.3f s for a heavy slot.", self.waited_s)

    async def take_within(self, wait_s: float) -> bool:
        """Wait, without blocking the event loop, at most ``wait_s`` seconds for a slot.

        Args:
            wait_s (float): Seconds to wait at most.

        Returns:
            bool: ``True`` when a slot is held, ``False`` when none was free in time.
        """
        self.waited_s = 0.0
        if self.try_take():
            return True
        started_s = time.monotonic()
        while not self.try_take():
            remaining_s = started_s + wait_s - time.monotonic()
            if remaining_s <= 0:
                self.waited_s = time.monotonic() - started_s
                self.logger.info("No heavy slot was free among %d within %s s.", self.slots, wait_s)
                return False
            await asyncio.sleep(min(self.poll_interval_s, remaining_s))
        self.waited_s = time.monotonic() - started_s
        self.logger.debug("Waited %.3f s for a heavy slot.", self.waited_s)
        return True
