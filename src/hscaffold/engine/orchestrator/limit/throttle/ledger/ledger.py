from __future__ import annotations

# Standard library imports
import json
import os
from datetime import UTC, datetime
from hashlib import sha256
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional
from uuid import uuid4

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.file.lock.exception import SELockUnavailableError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.engine.orchestrator.limit.throttle.exception import SEThrottleFolderError
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot


class ThrottleLedger:
    """The state of the machine throttle that every session of the machine shares, kept in one folder.

    Attributes:
        LOCK_TIMEOUT_S (ClassVar[float]): Seconds to wait for ``throttle.lock``.
        LEDGER_LOCK_NAME (ClassVar[str]): The name of the lock taken around a read and its writes.
        SLOTS_NAME (ClassVar[str]): The name of the folder that holds the slots.
        SETTINGS_NAME (ClassVar[str]): The name of the folder that holds the settings of the repositories.
        STARTS_NAME (ClassVar[str]): The name of the file that holds the starts.
        JSON_SUFFIX (ClassVar[str]): The suffix of a data file.
        LOCK_SUFFIX (ClassVar[str]): The suffix of a lock file.
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of a file being written.
        logger (Logger): The logger of the ledger.
        root (Path): The folder of the throttle.
        ledger_lock (FileLock): The lock taken around a read and its writes.
        slot_locks (Dict[str, FileLock]): The locks of the slots this ledger holds, by slot id.
        settings_locks (Dict[str, FileLock]): The locks of the settings this ledger holds, by settings name.

    Notes:
        - The folder holds ``throttle.lock``, ``starts.json``,
          ``slots/<slot-id>.json`` and ``settings/<key>.json``, each of the two with its ``.lock``.
        - **The caller holds** ``lock()`` **around a read
          and the writes that follow it.**
    """

    LOCK_TIMEOUT_S: ClassVar[float] = 10.0
    LEDGER_LOCK_NAME: ClassVar[str] = "throttle.lock"
    SLOTS_NAME: ClassVar[str] = "slots"
    SETTINGS_NAME: ClassVar[str] = "settings"
    STARTS_NAME: ClassVar[str] = "starts.json"
    JSON_SUFFIX: ClassVar[str] = ".json"
    LOCK_SUFFIX: ClassVar[str] = ".lock"
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the ledger without touching the disk.

        Args:
            folder (Path): The folder of the throttle, created on first use.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = folder
        self.ledger_lock = FileLock(folder / type(self).LEDGER_LOCK_NAME)
        self.slot_locks: Dict[str, FileLock] = {}
        self.settings_locks: Dict[str, FileLock] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry_path(self, kind: str, name: str, suffix: str) -> Path:
        """Give the path of one file of a slot or of settings.

        Args:
            kind (str): The name of the folder of the entry.
            name (str): The name of the entry.
            suffix (str): The file's suffix.

        Returns:
            Path: The path of the file.
        """
        return self.root / kind / f"{name}{suffix}"

    def _entry_names(self, kind: str) -> List[str]:
        """List the entries of a folder that have a data file.

        Args:
            kind (str): The name of the folder.

        Returns:
            List[str]: The names, sorted.
        """
        suffix = type(self).JSON_SUFFIX
        names = sorted(path.name[: -len(suffix)] for path in (self.root / kind).glob(f"*{suffix}"))
        self.logger.debug("Found %d entries in %s.", len(names), self.root / kind)
        return names

    def _take_entry_lock(self, kind: str, name: str) -> Optional[FileLock]:
        """Take the lock of an entry without waiting.

        Args:
            kind (str): The name of the folder of the entry.
            name (str): The name of the entry.

        Returns:
            Optional[FileLock]: The held lock, or ``None`` when another holder has it.

        Raises:
            SEThrottleFolderError: When the lock file cannot be created or opened.
        """
        lock = FileLock(self._entry_path(kind, name, type(self).LOCK_SUFFIX))
        try:
            taken = lock.try_acquire()
        except SELockUnavailableError as error:
            self.logger.error("Cannot open the lock %s: %s.", lock.path, type(error).__name__)
            raise SEThrottleFolderError(
                f"The lock file {lock.path} cannot be created or opened.",
                "Check that the throttle folder is a writable folder.",
            ) from error
        self.logger.debug("The lock %s was %s.", lock.path, "taken" if taken else "held elsewhere")
        return lock if taken else None

    def _remove_file(self, path: Path) -> bool:
        """Remove one file.

        Args:
            path (Path): The file to remove.

        Returns:
            bool: ``True`` when it was removed, ``False`` when it was absent.

        Raises:
            SEThrottleFolderError: When the file cannot be removed.
        """
        try:
            path.unlink()
        except FileNotFoundError:
            self.logger.debug("The file %s is already absent.", path)
            return False
        except OSError as error:
            self.logger.error("Cannot remove %s: %s.", path, type(error).__name__)
            raise SEThrottleFolderError(
                f"The file {path} cannot be removed.",
                "Check that its folder is writable and that no process holds it open.",
            ) from error
        self.logger.debug("Removed %s.", path)
        return True

    def _drop_dead(self, kind: str, name: str) -> bool:
        """Remove the files of an entry whose holder is gone, which its free lock tells.

        Args:
            kind (str): The name of the folder of the entry.
            name (str): The name of the entry, not held by this ledger.

        Returns:
            bool: ``True`` when the holder was gone and the files were removed.

        Raises:
            SEThrottleFolderError: When the lock cannot be opened or a file cannot be removed.
        """
        probe = self._take_entry_lock(kind, name)
        if probe is None:
            return False
        try:
            self._remove_file(self._entry_path(kind, name, type(self).JSON_SUFFIX))
        finally:
            probe.release()
        self._remove_file(probe.path)
        self.logger.debug("Dropped the entry %s of %s.", name, kind)
        return True

    def _read_text(self, path: Path) -> str:
        """Read one data file.

        Args:
            path (Path): The file to read.

        Returns:
            str: Its content.

        Raises:
            SEThrottleFolderError: When the file cannot be read as UTF-8.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEThrottleFolderError(
                f"The file {path} cannot be read.",
                "Remove the file, or fix its content.",
            ) from error
        self.logger.debug("Read %s.", path)
        return text

    def _write_atomically(self, path: Path, text: str) -> None:
        """Write a file through a temporary file of the same folder, then replace.

        Args:
            path (Path): The file to write.
            text (str): Its content.

        Raises:
            SEThrottleFolderError: When the file cannot be written.
        """
        temporary = path.with_name(f"{path.name}.{uuid4().hex}{type(self).TEMPORARY_SUFFIX}")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(text, encoding="utf-8")
            os.replace(temporary, path)
        except OSError as error:
            if temporary.is_file():
                temporary.unlink()
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEThrottleFolderError(
                f"The file {path} cannot be written.",
                "Check that its folder is writable.",
            ) from error
        self.logger.debug("Wrote %s.", path)

    def _read_starts(self) -> List[datetime]:
        """Read every recorded start.

        Returns:
            List[datetime]: The starts, none when there is no ``starts.json``.

        Raises:
            SEThrottleFolderError: When the file cannot be read or does not hold timezone-aware times.
        """
        path = self.root / type(self).STARTS_NAME
        if not path.is_file():
            self.logger.debug("No start is recorded in %s.", self.root)
            return []
        text = self._read_text(path)
        try:
            data: JsonValue = json.loads(text)
            moments = [datetime.fromisoformat(str(item)) for item in data] if isinstance(data, list) else None
        except ValueError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEThrottleFolderError(
                f"The starts file {path} is not valid.",
                "Remove the file, or fix its content.",
            ) from error
        if moments is None or any(moment.utcoffset() is None for moment in moments):
            self.logger.error("The file %s holds no list of timezone-aware times.", path)
            raise SEThrottleFolderError(
                f"The starts file {path} is not valid.",
                "Remove the file, or fix its content.",
            )
        return moments

    def _write_starts(self, moments: List[datetime]) -> None:
        """Write the recorded starts.

        Args:
            moments (List[datetime]): The starts to keep.

        Raises:
            SEThrottleFolderError: When the file cannot be written.
        """
        text = json.dumps([moment.astimezone(UTC).isoformat() for moment in moments])
        self._write_atomically(self.root / type(self).STARTS_NAME, text)
        self.logger.debug("Kept %d starts.", len(moments))

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def folder(self) -> Path:
        """Give the folder of the throttle.

        Returns:
            Path: The folder.
        """
        return self.root

    def lock(self) -> None:
        """Take ``throttle.lock``, waiting up to ``LOCK_TIMEOUT_S``.

        Raises:
            SELockTimeoutError: When the lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.
        """
        self.logger.debug("Taking the ledger lock of %s.", self.root)
        self.ledger_lock.acquire(type(self).LOCK_TIMEOUT_S)

    def unlock(self) -> None:
        """Release ``throttle.lock``, doing nothing when it is not held."""
        self.ledger_lock.release()

    def live_slots(self) -> List[ThrottleSlot]:
        """List the slots whose holder is alive, dropping those whose holder is gone.

        Returns:
            List[ThrottleSlot]: The live slots, sorted by ``taken_at`` then ``slot_id``.

        Raises:
            SEThrottleFolderError: When a slot file cannot be read, removed or is not valid.
        """
        kind = type(self).SLOTS_NAME
        slots: List[ThrottleSlot] = []
        for name in self._entry_names(kind):
            if name not in self.slot_locks and self._drop_dead(kind, name):
                self.logger.warning("Dropped the slot %s, whose holder is gone.", name)
                continue
            path = self._entry_path(kind, name, type(self).JSON_SUFFIX)
            text = self._read_text(path)
            try:
                slots.append(ThrottleSlot.model_validate_json(text))
            except (ValidationError, SEError) as error:
                self.logger.error("Invalid slot file %s: %s.", path, type(error).__name__)
                raise SEThrottleFolderError(
                    f"The slot file {path} is not valid.",
                    "Remove the file, or fix its content.",
                ) from error
        slots.sort(key=lambda slot: (slot.taken_at, slot.slot_id if slot.slot_id else ""))
        self.logger.debug("Found %d live slots in %s.", len(slots), self.root)
        return slots

    def add_slot(self, slot: ThrottleSlot) -> None:
        """Keep the lock of a slot, then write its file.

        Args:
            slot (ThrottleSlot): The slot to add, with its ``slot_id``.

        Raises:
            SEThrottleFolderError: When ``slot_id`` is ``None``, its lock is held elsewhere or a write fails.
        """
        slot_id = slot.slot_id
        if slot_id is None:
            self.logger.error("Cannot add a slot without a slot id.")
            raise SEThrottleFolderError(
                "The slot has no slot id.",
                "Give the slot a slot id before adding it.",
            )
        kind = type(self).SLOTS_NAME
        lock = self.slot_locks.get(slot_id) or self._take_entry_lock(kind, slot_id)
        if lock is None:
            self.logger.error("The slot %s is held by another holder.", slot_id)
            raise SEThrottleFolderError(
                f"The slot {slot_id} is held by another holder.",
                "Give the slot a new slot id.",
            )
        self.slot_locks[slot_id] = lock
        self._write_atomically(
            self._entry_path(kind, slot_id, type(self).JSON_SUFFIX), slot.model_dump_json(by_alias=True)
        )
        self.logger.info("Added the slot %s of %s.", slot_id, slot.task)

    def remove_slot(self, slot_id: str) -> bool:
        """Remove the file of a slot, then the lock of it when this ledger holds it.

        Args:
            slot_id (str): The id of the slot.

        Returns:
            bool: ``True`` when the slot's file was removed, ``False`` when it was absent.

        Raises:
            SEThrottleFolderError: When a file cannot be removed.

        Notes:
            - **A lock held by another process is never removed**, which Windows would refuse.
        """
        kind = type(self).SLOTS_NAME
        removed = self._remove_file(self._entry_path(kind, slot_id, type(self).JSON_SUFFIX))
        lock = self.slot_locks.pop(slot_id, None)
        if lock is not None:
            lock.release()
            self._remove_file(lock.path)
        self.logger.info("Gave back the slot %s: %s.", slot_id, "removed" if removed else "already absent")
        return removed

    def starts(self, since: datetime) -> List[datetime]:
        """List the starts after a time, pruning the older ones from ``starts.json``.

        Args:
            since (datetime): The time before which, or at which, a start is forgotten.

        Returns:
            List[datetime]: The later starts, sorted.

        Raises:
            SEThrottleFolderError: When the file cannot be read, written or is not valid.
        """
        moments = self._read_starts()
        recent = sorted(moment for moment in moments if moment > since)
        if len(recent) < len(moments):
            self._write_starts(recent)
        self.logger.debug("Found %d starts since %s.", len(recent), since)
        return recent

    def add_start(self, moment: datetime) -> None:
        """Record one start.

        Args:
            moment (datetime): When the agent started, timezone-aware.

        Raises:
            SEThrottleFolderError: When the file cannot be read, written or is not valid.
        """
        self._write_starts([*self._read_starts(), moment])
        self.logger.info("Recorded a start at %s.", moment)

    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None:
        """Write the settings of a repository and keep their lock for the life of the ledger.

        Args:
            repository (str): The key of the repository.
            config (OrchestratorThrottleConfig): Its settings.

        Raises:
            SEThrottleFolderError: When the lock cannot be opened or the file cannot be written.

        Notes:
            - When another process of the repository holds the lock, the file is still written
              and a later call takes the lock once it is free.
        """
        kind = type(self).SETTINGS_NAME
        name = sha256(repository.encode("utf-8")).hexdigest()[:16]
        lock = self.settings_locks.get(name) or self._take_entry_lock(kind, name)
        if lock is not None:
            self.settings_locks[name] = lock
        self._write_atomically(
            self._entry_path(kind, name, type(self).JSON_SUFFIX), config.model_dump_json(by_alias=True)
        )
        self.logger.info("Registered the settings %s.", name)

    def live_settings(self) -> List[OrchestratorThrottleConfig]:
        """List the settings whose repository lock is held, dropping the others.

        Returns:
            List[OrchestratorThrottleConfig]: The live settings.

        Raises:
            SEThrottleFolderError: When a settings file cannot be read, removed or is not valid.
        """
        kind = type(self).SETTINGS_NAME
        settings: List[OrchestratorThrottleConfig] = []
        for name in self._entry_names(kind):
            if name not in self.settings_locks and self._drop_dead(kind, name):
                self.logger.info("Dropped the settings %s, whose holder is gone.", name)
                continue
            path = self._entry_path(kind, name, type(self).JSON_SUFFIX)
            text = self._read_text(path)
            try:
                settings.append(OrchestratorThrottleConfig.model_validate_json(text))
            except (ValidationError, SEError) as error:
                self.logger.error("Invalid settings file %s: %s.", path, type(error).__name__)
                raise SEThrottleFolderError(
                    f"The settings file {path} is not valid.",
                    "Remove the file, or fix its content.",
                ) from error
        self.logger.debug("Found %d live settings in %s.", len(settings), self.root)
        return settings
