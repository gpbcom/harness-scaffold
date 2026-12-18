from __future__ import annotations

# Standard library imports
import hashlib
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.file.lock.exception import SELockError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.telemetry.enums import TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.model.module.telemetry.record.record import TelemetryRecord
from hscaffold.module.telemetry.exception import SETelemetryBusyError


class TelemetryQueue:
    """The record of one project on this machine: the consent and the events not sent yet.

    Attributes:
        FOLDER_PARTS (ClassVar[Tuple[str, ...]]): The folders under the home that hold every record.
        RECORD_NAME (ClassVar[str]): The name of the record file.
        LOCK_NAME (ClassVar[str]): The name of the lock file.
        DIGEST_LENGTH (ClassVar[int]): The hexadecimal characters of the digest that name the project's folder.
        EVENTS_MAX (ClassVar[int]): The events a queue keeps at most.
        LOCK_TRIES (ClassVar[int]): The times the lock is tried before giving up.
        LOCK_POLL_INTERVAL_S (ClassVar[float]): The seconds between two tries of the lock.
        project (Path): The project's folder.
        home (Path): The home folder the records live under.
        text (TextFile): The reader and writer of the record.
        logger (Logger): The logger of the queue.

    Notes:
        - **A command never waits**: the lock is tried a few times, then given up.
        - The folder's name is a digest of the project's path, which is written nowhere.
        - Building the queue touches no file.
    """

    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "telemetry")
    RECORD_NAME: ClassVar[str] = "record.json"
    LOCK_NAME: ClassVar[str] = "record.lock"
    DIGEST_LENGTH: ClassVar[int] = 16
    EVENTS_MAX: ClassVar[int] = 500
    LOCK_TRIES: ClassVar[int] = 10
    LOCK_POLL_INTERVAL_S: ClassVar[float] = 0.02

    def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the queue of a project without touching any file.

        Args:
            project (Path): The project's folder.
            home (Optional[Path]): The home folder, ``Path.home()`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project = project
        self.home = home if home is not None else Path.home()
        self.text = TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _take_lock(self) -> Optional[FileLock]:
        """Try the lock a few times without waiting long.

        Returns:
            Optional[FileLock]: The lock held, or ``None`` when another holder keeps it or it cannot be opened.
        """
        lock = FileLock(self.folder / self.LOCK_NAME)
        for attempt in range(self.LOCK_TRIES):
            try:
                if lock.try_acquire():
                    return lock
            except SELockError:
                self.logger.info("The telemetry lock %s cannot be opened.", lock.path)
                return None
            if attempt < self.LOCK_TRIES - 1:
                time.sleep(self.LOCK_POLL_INTERVAL_S)
        self.logger.info("The telemetry lock %s is held by another process.", lock.path)
        return None

    def _write(self, record: TelemetryRecord) -> None:
        """Write the record atomically.

        Args:
            record (TelemetryRecord): The record to keep.

        Raises:
            SETextFileUnwritable: If the file cannot be written.
        """
        self.logger.debug("Writing %d events.", len(record.events))
        self.text.replace_text(self.path, record.model_dump_json())

    def _write_quietly(self, record: TelemetryRecord) -> bool:
        """Write the record, giving up without a raise when it cannot be written.

        Args:
            record (TelemetryRecord): The record to keep.

        Returns:
            bool: ``True`` when the record was written.
        """
        try:
            self._write(record)
        except SETextFileUnwritable as error:
            self.logger.info("The telemetry record cannot be written: %s.", type(error).__name__)
            return False
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def folder(self) -> Path:
        """Return the folder of the project's record.

        Returns:
            Path: The folder named after a digest of the project's resolved path.
        """
        digest = hashlib.sha256(str(self.project.resolve()).encode("utf-8")).hexdigest()
        self.logger.debug("The project's record folder is named %s.", digest[: self.DIGEST_LENGTH])
        return self.home.joinpath(*self.FOLDER_PARTS, digest[: self.DIGEST_LENGTH])

    @property
    def path(self) -> Path:
        """Return the record file.

        Returns:
            Path: The record file, in the project's folder.
        """
        return self.folder / self.RECORD_NAME

    def read(self) -> TelemetryRecord:
        """Read the record, an empty one when it is missing, unreadable or invalid.

        Returns:
            TelemetryRecord: The record kept, or an empty one.
        """
        if not self.path.is_file():
            self.logger.debug("No telemetry record at %s.", self.path)
            return TelemetryRecord()
        try:
            record = TelemetryRecord.model_validate_json(self.text.read(self.path))
        except (SETextFileUnreadable, ValidationError, SEException) as error:
            self.logger.info("The telemetry record %s is not usable: %s.", self.path, type(error).__name__)
            return TelemetryRecord()
        self.logger.debug("Read %d events.", len(record.events))
        return record

    def set_consent(self, consent: TelemetryConsent) -> None:
        """Keep the answer of the person, a refusal emptying the events.

        Args:
            consent (TelemetryConsent): The answer.

        Raises:
            SETelemetryBusyError: When another process holds the record.
            SETextFileUnwritable: When the record cannot be written.
        """
        lock = self._take_lock()
        if lock is None:
            self.logger.error("The telemetry record %s is busy.", self.path)
            raise SETelemetryBusyError(
                "Another process holds the telemetry record.",
                "Run the command again in a moment.",
            )
        try:
            events = self.read().events if consent == TelemetryConsent.GRANTED else []
            self._write(TelemetryRecord(consent=consent, events=events))
        finally:
            lock.release()
        self.logger.info("Kept the telemetry consent %s.", consent.value)

    def add(self, event: TelemetryEvent) -> bool:
        """Queue one event when the consent is granted and there is room.

        Args:
            event (TelemetryEvent): The event.

        Returns:
            bool: ``True`` when the event was queued, ``False`` with nothing written otherwise.
        """
        if not self.path.is_file():
            self.logger.debug("No telemetry record, the event is not queued.")
            return False
        lock = self._take_lock()
        if lock is None:
            return False
        try:
            record = self.read()
            if record.consent != TelemetryConsent.GRANTED:
                self.logger.debug("The consent is not granted, the event is not queued.")
                return False
            if len(record.events) >= self.EVENTS_MAX:
                self.logger.info("The telemetry queue is full, the event is not queued.")
                return False
            events: List[TelemetryEvent] = [*record.events, event]
            return self._write_quietly(TelemetryRecord(consent=record.consent, events=events))
        finally:
            lock.release()

    def drop(self, count: int) -> None:
        """Remove the first events, those that were sent.

        Args:
            count (int): The events to remove.
        """
        if not self.path.is_file():
            self.logger.debug("No telemetry record, nothing to drop.")
            return
        lock = self._take_lock()
        if lock is None:
            return
        try:
            record = self.read()
            self._write_quietly(TelemetryRecord(consent=record.consent, events=record.events[max(count, 0) :]))
        finally:
            lock.release()

    def clear_events(self) -> None:
        """Remove the events and keep the consent, touching nothing when there is no event."""
        if not self.read().events:
            self.logger.debug("No telemetry event to clear.")
            return
        lock = self._take_lock()
        if lock is None:
            return
        try:
            record = self.read()
            self._write_quietly(TelemetryRecord(consent=record.consent, events=[]))
        finally:
            lock.release()

    def remove(self) -> None:
        """Delete the record file when it exists, creating nothing."""
        if not self.path.is_file():
            self.logger.debug("No telemetry record to remove.")
            return
        self.text.remove(self.path)
