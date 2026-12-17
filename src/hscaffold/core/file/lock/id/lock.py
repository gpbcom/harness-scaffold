from __future__ import annotations

# Standard library imports
import os
import socket
import time
from datetime import UTC, datetime
from logging import Logger, getLogger
from os import open as create_file
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.spec.exception import SESpecIdLockTimeout


class IdAllocationLock:
    """The lock of the ID allocation of one specifications folder, a file created exclusively.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the lock file.
        TIMEOUT_S (ClassVar[float]): The default time to wait for the lock, in seconds.
        POLL_INTERVAL_S (ClassVar[float]): The default time between two attempts, in seconds.
        folder (Path): The specifications folder the lock guards.
        path (Path): The lock file.
        timeout_s (float): The time to wait for the lock, in seconds.
        poll_interval_s (float): The time between two attempts, in seconds.
        held (bool): Whether this instance holds the lock.
        logger (Logger): Logger instance.

    Notes:
        - **Only ``os.open`` with ``O_CREAT | O_EXCL`` is used**, so that the lock works on Windows, macOS and Linux.
    """

    FILE_NAME: ClassVar[str] = ".ids.lock"
    TIMEOUT_S: ClassVar[float] = 10.0
    POLL_INTERVAL_S: ClassVar[float] = 0.05

    def __init__(
        self,
        folder: Path,
        timeout_s: Optional[float] = None,
        poll_interval_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the lock, not yet held.

        Args:
            folder (Path): The specifications folder to guard.
            timeout_s (Optional[float]): The time to wait for the lock, ``TIMEOUT_S`` when ``None``.
            poll_interval_s (Optional[float]): The time between attempts, ``POLL_INTERVAL_S`` when ``None``.
            logger (Optional[Logger]): Logger instance.
        """
        self.folder = folder
        self.path = folder / self.FILE_NAME
        self.timeout_s = self.TIMEOUT_S if timeout_s is None else timeout_s
        self.poll_interval_s = self.POLL_INTERVAL_S if poll_interval_s is None else poll_interval_s
        self.held = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _holder_text(self) -> str:
        """Write the text that names this process as the holder.

        Returns:
            str: ``pid <pid> on <host> since <UTC ISO time>``.
        """
        now = datetime.now(UTC).isoformat()
        self.logger.debug("Writing the holder text of %s.", self.path)
        return f"pid {os.getpid()} on {socket.gethostname()} since {now}"

    def _try_create(self) -> bool:
        """Try once to create the lock file exclusively.

        Returns:
            bool: ``True`` when the file was created, ``False`` when it already exists.
        """
        try:
            descriptor = create_file(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            self.logger.debug("The lock %s is held.", self.path)
            return False
        try:
            os.write(descriptor, self._holder_text().encode("utf-8"))
        finally:
            os.close(descriptor)
        self.logger.debug("Created the lock file %s.", self.path)
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def holder(self) -> Optional[str]:
        """Read who holds the lock.

        Returns:
            Optional[str]: The text of the lock file, or ``None`` when the lock is free.
        """
        try:
            text = self.path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            self.logger.debug("The lock %s has no readable holder.", self.path)
            return None
        return text

    def acquire(self) -> None:
        """Take the lock, retrying until the timeout.

        Raises:
            SESpecIdLockTimeout: If the lock is still held after ``timeout_s``.
        """
        deadline = time.monotonic() + self.timeout_s
        self.logger.debug("Taking the lock %s.", self.path)
        while not self._try_create():
            if time.monotonic() >= deadline:
                holder = self.holder() or "an unknown holder"
                self.logger.error("The lock %s is still held by %s.", self.path, holder)
                raise SESpecIdLockTimeout(
                    f"The ID lock is held by {holder}.",  # noqa: E501
                    f"Wait for it to finish, or remove {self.path} if that process is gone.",
                )
            time.sleep(self.poll_interval_s)
        self.held = True
        self.logger.info("Took the lock %s.", self.path)

    def release(self) -> None:
        """Remove the lock file when this instance holds it, and do nothing otherwise."""
        if not self.held:
            self.logger.debug("The lock %s is not held by this instance.", self.path)
            return
        self.held = False
        try:
            self.path.unlink()
        except FileNotFoundError:
            self.logger.warning("The lock %s was already removed.", self.path)
            return
        self.logger.info("Released the lock %s.", self.path)
