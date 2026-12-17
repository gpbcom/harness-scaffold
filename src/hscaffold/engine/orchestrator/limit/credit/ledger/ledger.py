from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional
from uuid import uuid4

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.engine.orchestrator.limit.credit.exception import SECreditFolderError
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.hold.hold import CreditHold


class CreditLedger:
    """The state one provider shares with every session of the machine, kept in its folder.

    Attributes:
        LOCK_TIMEOUT_S (ClassVar[float]): Seconds to wait for ``ledger.lock``.
        LEDGER_LOCK_NAME (ClassVar[str]): The name of the lock taken around a read and its writes.
        HOLD_NAME (ClassVar[str]): The name of the file that holds the hold.
        SHARES_NAME (ClassVar[str]): The name of the folder that holds the shares.
        JSON_SUFFIX (ClassVar[str]): The suffix of a data file.
        LOCK_SUFFIX (ClassVar[str]): The suffix of a lock file.
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of a file being written.
        logger (Logger): The logger of the ledger.
        root (Path): The provider's folder.
        ledger_lock (FileLock): The lock taken around a read and its writes.
        share_locks (Dict[str, FileLock]): The locks of the shares this ledger holds, by share id.

    Notes:
        - The folder holds ``ledger.lock``, ``hold.json``
          and ``shares/<share-id>.json`` with its ``.lock``.
        - **The caller holds** ``lock()`` **around a read
          and the writes that follow it.**
    """

    LOCK_TIMEOUT_S: ClassVar[float] = 10.0
    LEDGER_LOCK_NAME: ClassVar[str] = "ledger.lock"
    HOLD_NAME: ClassVar[str] = "hold.json"
    SHARES_NAME: ClassVar[str] = "shares"
    JSON_SUFFIX: ClassVar[str] = ".json"
    LOCK_SUFFIX: ClassVar[str] = ".lock"
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the ledger without touching the disk.

        Args:
            folder (Path): The provider's folder, created on first use.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = folder
        self.ledger_lock = FileLock(folder / type(self).LEDGER_LOCK_NAME)
        self.share_locks: Dict[str, FileLock] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _share_path(self, share_id: str, suffix: str) -> Path:
        """Give the path of one file of a share.

        Args:
            share_id (str): The share's identifier.
            suffix (str): The file's suffix.

        Returns:
            Path: The path of the file.
        """
        return self.root / type(self).SHARES_NAME / f"{share_id}{suffix}"

    def _write_atomically(self, path: Path, text: str) -> None:
        """Write a file through a temporary file of the same folder, then replace.

        Args:
            path (Path): The file to write.
            text (str): Its content.

        Raises:
            SECreditFolderError: When the file cannot be written.
        """
        temporary = path.with_name(f"{path.name}.{uuid4().hex}{type(self).TEMPORARY_SUFFIX}")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(text, encoding="utf-8")
            os.replace(temporary, path)
        except OSError as error:
            temporary.unlink(missing_ok=True)
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SECreditFolderError(
                f"The file {path} cannot be written.",
                "Check that its folder is writable.",
            ) from error

    def _read_grant(self, path: Path) -> CreditGrant:
        """Read one share file.

        Args:
            path (Path): The share file.

        Returns:
            CreditGrant: The grant it holds.

        Raises:
            SECreditFolderError: When the file cannot be read or is not a valid grant.
        """
        try:
            return CreditGrant.model_validate_json(path.read_text(encoding="utf-8"))
        except (ValidationError, OSError, SEError) as error:
            self.logger.error("Cannot read the share %s: %s.", path, type(error).__name__)
            raise SECreditFolderError(
                f"The share file {path} cannot be read or is not valid.",
                "Remove the file, or fix its content.",
            ) from error

    def _drop_share(self, share_id: str) -> None:
        """Release this ledger's lock of a share and remove both of its files.

        Args:
            share_id (str): The share's identifier.

        Raises:
            SECreditFolderError: When a file cannot be removed.
        """
        lock = self.share_locks.pop(share_id, None)
        if lock is not None:
            lock.release()
        try:
            self._share_path(share_id, type(self).JSON_SUFFIX).unlink(missing_ok=True)
            self._share_path(share_id, type(self).LOCK_SUFFIX).unlink(missing_ok=True)
        except OSError as error:
            self.logger.error("Cannot remove the share %s: %s.", share_id, type(error).__name__)
            raise SECreditFolderError(
                f"The files of the share {share_id} cannot be removed.",
                "Check that the folder is writable and that no process holds them open.",
            ) from error

    def _is_dead(self, share_id: str) -> bool:
        """Tell whether the holder of a share is gone, by taking its lock.

        Args:
            share_id (str): The share's identifier.

        Returns:
            bool: ``True`` when the lock could be taken, so nobody holds it.
        """
        if share_id in self.share_locks:
            return False
        probe = FileLock(self._share_path(share_id, type(self).LOCK_SUFFIX))
        dead = probe.try_acquire()
        probe.release()
        self.logger.debug("The share %s is %s.", share_id, "dead" if dead else "alive")
        return dead

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def folder(self) -> Path:
        """Give the provider's folder.

        Returns:
            Path: The folder.
        """
        return self.root

    def lock(self) -> None:
        """Take ``ledger.lock``, waiting up to ``LOCK_TIMEOUT_S``.

        Raises:
            SELockTimeoutError: When the lock is not taken in time.
            SELockUnavailableError: When the folder or the lock file cannot be created.
        """
        self.logger.debug("Taking the ledger lock of %s.", self.root)
        self.ledger_lock.acquire(type(self).LOCK_TIMEOUT_S)

    def unlock(self) -> None:
        """Release ``ledger.lock``, doing nothing when it is not held."""
        self.ledger_lock.release()

    def live_shares(self) -> List[CreditGrant]:
        """List the shares whose holder is alive, releasing those whose holder is dead.

        Returns:
            List[CreditGrant]: The live grants, sorted by ``taken_at`` then ``share_id``.

        Raises:
            SECreditFolderError: When a share file cannot be read or is not valid.
        """
        shares_folder = self.root / type(self).SHARES_NAME
        if not shares_folder.is_dir():
            return []
        grants: List[CreditGrant] = []
        for path in sorted(shares_folder.glob(f"*{type(self).JSON_SUFFIX}")):
            share_id = path.name[: -len(type(self).JSON_SUFFIX)]
            grant = self._read_grant(path)
            if self._is_dead(share_id):
                self.logger.warning("Released the share %s, whose holder is gone.", share_id)
                self._drop_share(share_id)
                continue
            grants.append(grant)
        grants.sort(key=lambda grant: (grant.taken_at, grant.share_id if grant.share_id else ""))
        self.logger.debug("Found %d live shares in %s.", len(grants), self.root)
        return grants

    def add_share(self, grant: CreditGrant) -> None:
        """Keep the lock of a share, then write its file.

        Args:
            grant (CreditGrant): The grant to add, with its ``share_id``.

        Raises:
            SECreditFolderError: When ``share_id`` is ``None`` or a file cannot be written.
        """
        share_id = grant.share_id
        if share_id is None:
            self.logger.error("Cannot add a share without a share id.")
            raise SECreditFolderError(
                "The share has no share id.",
                "Give the grant a share id before adding it.",
            )
        lock = FileLock(self._share_path(share_id, type(self).LOCK_SUFFIX))
        lock.try_acquire()
        self.share_locks[share_id] = lock
        self._write_atomically(self._share_path(share_id, type(self).JSON_SUFFIX), grant.model_dump_json(by_alias=True))
        self.logger.info("Added the share %s of %s.", share_id, grant.task)

    def remove_share(self, grant: CreditGrant) -> None:
        """Release this ledger's lock of a share and remove its files.

        Args:
            grant (CreditGrant): The grant to remove.
        """
        share_id = grant.share_id
        if share_id is None:
            return
        self._drop_share(share_id)
        self.logger.info("Removed the share %s.", share_id)

    def read_hold(self) -> Optional[CreditHold]:
        """Read the hold.

        Returns:
            Optional[CreditHold]: The hold, or ``None`` when there is no ``hold.json``.

        Raises:
            SECreditFolderError: When the file cannot be read or is not a valid hold.
        """
        path = self.root / type(self).HOLD_NAME
        if not path.is_file():
            return None
        try:
            return CreditHold.model_validate_json(path.read_text(encoding="utf-8"))
        except (ValidationError, OSError, SEError) as error:
            self.logger.error("Cannot read the hold %s: %s.", path, type(error).__name__)
            raise SECreditFolderError(
                f"The hold file {path} cannot be read or is not valid.",
                "Remove the file, or fix its content.",
            ) from error

    def write_hold(self, hold: CreditHold) -> None:
        """Write the hold.

        Args:
            hold (CreditHold): The hold to write.

        Raises:
            SECreditFolderError: When the file cannot be written.
        """
        self._write_atomically(self.root / type(self).HOLD_NAME, hold.model_dump_json(by_alias=True))
        self.logger.info("Wrote the hold until %s.", hold.until)
