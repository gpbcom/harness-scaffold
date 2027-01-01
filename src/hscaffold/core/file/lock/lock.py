from __future__ import annotations

# Standard library imports
import asyncio
import importlib
import os
import time
from logging import Logger, getLogger
from os import open as open_descriptor
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.file.lock.exception import SELockTimeoutError, SELockUnavailableError


class FileLock:
    """An exclusive lock on one file, released by the operating system when its holder dies.

    Attributes:
        WINDOWS_NAME (ClassVar[str]): The value of ``os.name`` on Windows.
        POSIX_MODULE (ClassVar[str]): The module that locks on POSIX systems.
        WINDOWS_MODULE (ClassVar[str]): The module that locks on Windows.
        path (Path): The lock file.
        logger (Logger): The logger of the lock.
        handle (Optional[int]): The open file descriptor while the lock is held, else ``None``.

    Notes:
        - **The lock is held through an open handle.**
            The system drops it when the process ends, even if killed.
        - On POSIX it uses ``flock``, never ``lockf``,
          whose locks belong to the whole process.
    """

    WINDOWS_NAME: ClassVar[str] = "nt"
    POSIX_MODULE: ClassVar[str] = "fcntl"
    WINDOWS_MODULE: ClassVar[str] = "msvcrt"

    def __init__(self, path: Path, logger: Optional[Logger] = None) -> None:
        """Create the lock without opening anything.

        Args:
            path (Path): The lock file.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.path = path
        self.logger = logger if logger else getLogger(__name__)
        self.handle: Optional[int] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _open(self) -> int:
        """Create the folders and the file, and open the file.

        Returns:
            int: The file descriptor of the opened file.

        Raises:
            SELockUnavailableError: When the folder or the file cannot be created or opened.
        """
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            return open_descriptor(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        except OSError as error:
            self.logger.error("Cannot open the lock file %s: %s.", self.path, type(error).__name__)
            raise SELockUnavailableError(
                f"The lock file {self.path} cannot be created or opened.",
                "Check that its folder exists, is a folder and is writable.",
            ) from error

    def _lock(self, fd: int) -> bool:
        """Take the system lock on a descriptor without waiting.

        Args:
            fd (int): The file descriptor to lock.

        Returns:
            bool: ``True`` when the lock is taken, ``False`` when another holder has it.
        """
        try:
            if os.name == type(self).WINDOWS_NAME:
                module = importlib.import_module(type(self).WINDOWS_MODULE)
                os.lseek(fd, 0, os.SEEK_SET)
                module.locking(fd, module.LK_NBLCK, 1)
            else:
                module = importlib.import_module(type(self).POSIX_MODULE)
                module.flock(fd, module.LOCK_EX | module.LOCK_NB)
        except OSError as error:
            self.logger.debug("The system refused the lock on %s: %s.", self.path, type(error).__name__)
            return False
        return True

    def _unlock(self, fd: int) -> None:
        """Drop the system lock on a descriptor.

        Args:
            fd (int): The file descriptor to unlock.
        """
        try:
            if os.name == type(self).WINDOWS_NAME:
                module = importlib.import_module(type(self).WINDOWS_MODULE)
                os.lseek(fd, 0, os.SEEK_SET)
                module.locking(fd, module.LK_UNLCK, 1)
            else:
                module = importlib.import_module(type(self).POSIX_MODULE)
                module.flock(fd, module.LOCK_UN)
        except OSError as error:
            self.logger.warning("The lock on %s could not be unlocked: %s.", self.path, type(error).__name__)

    def _check_deadline(self, deadline: float, timeout_s: float) -> None:
        """Refuse to wait any longer once the deadline has passed.

        Args:
            deadline (float): The reading of ``time.monotonic`` after which the wait is over.
            timeout_s (float): Seconds the caller waits at most, quoted in the error.

        Raises:
            SELockTimeoutError: When the deadline has passed.
        """
        if time.monotonic() >= deadline:
            self.logger.error("The lock %s was not taken within %s s.", self.path, timeout_s)
            raise SELockTimeoutError(
                f"The lock {self.path} was not taken within {timeout_s} seconds.",
                "Wait for the other holder to release it, or raise the timeout.",
            )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def held(self) -> bool:
        """Tell whether this instance holds the lock.

        Returns:
            bool: ``True`` when it does.
        """
        return self.handle is not None

    def try_acquire(self) -> bool:
        """Take the lock without waiting.

        Returns:
            bool: ``True`` when this instance holds the lock, ``False`` when another holder has it.

        Raises:
            SELockUnavailableError: When the folder or the file cannot be created or opened.
        """
        if self.handle is not None:
            return True
        self.logger.debug("Trying to take the lock %s.", self.path)
        fd = self._open()
        if not self._lock(fd):
            os.close(fd)
            self.logger.debug("The lock %s is held by another holder.", self.path)
            return False
        self.handle = fd
        self.logger.info("Took the lock %s.", self.path)
        return True

    def acquire(self, timeout_s: float, poll_interval_s: float = 0.05) -> None:
        """Wait for the lock until the timeout.

        Args:
            timeout_s (float): Seconds to wait at most.
            poll_interval_s (float): Seconds between two tries.

        Raises:
            SELockTimeoutError: When the lock is not taken within the timeout.
            SELockUnavailableError: When the folder or the file cannot be created or opened.
        """
        self.logger.debug("Waiting up to %s s for the lock %s.", timeout_s, self.path)
        deadline = time.monotonic() + timeout_s
        while not self.try_acquire():
            self._check_deadline(deadline, timeout_s)
            time.sleep(poll_interval_s)

    def release(self) -> None:
        """Unlock and close the handle, doing nothing when the lock is not held."""
        if self.handle is None:
            return
        fd = self.handle
        self.handle = None
        self._unlock(fd)
        os.close(fd)
        self.logger.info("Released the lock %s.", self.path)

    async def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None:
        """Wait for the lock until the timeout, letting other coroutines run between two tries.

        Args:
            timeout_s (float): Seconds to wait at most.
            poll_interval_s (float): Seconds between two tries.

        Raises:
            SELockTimeoutError: When the lock is not taken within the timeout.
            SELockUnavailableError: When the folder or the file cannot be created or opened.
        """
        self.logger.debug("Waiting up to %s s for the lock %s without a thread.", timeout_s, self.path)
        deadline = time.monotonic() + timeout_s
        while not self.try_acquire():
            self._check_deadline(deadline, timeout_s)
            await asyncio.sleep(poll_interval_s)
