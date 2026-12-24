from __future__ import annotations

# Standard library imports
import os
import shutil
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.lifecycle.workflow.exception import SEWorkflowSnapshotFailed


class PackSnapshot:
    """A copy of the lock and of some pack folders, to put back when an update fails.

    Attributes:
        FOLDER_PREFIX (ClassVar[str]): The start of the name of a snapshot folder, in ``<root>/.hscaffold/``.
        root (Path): The project root.
        store (PackStore): What places the pack folders.
        lock (PackLockFile): What places the lock file.
        tree (FileTree): What removes folders, read-only files included.
        folder (Optional[Path]): The snapshot folder once taken, ``None`` otherwise.
        copies (Dict[Path, Optional[Path]]): Each recorded place and its copy, ``None`` when there was nothing there.
        logger (Logger): The logger of the class.

    Notes:
        - **The content of a file is never logged**, only paths, counts and type names.
        - **The snapshot folder is removed by ``restore``, even when it fails.**
    """

    FOLDER_PREFIX: ClassVar[str] = "snapshot-"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create an empty snapshot.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.store = PackStore(root)
        self.lock = PackLockFile()
        self.tree = FileTree()
        self.folder: Optional[Path] = None
        self.copies: Dict[Path, Optional[Path]] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _failed_file(self, error: OSError, fallback: Path) -> str:
        """Find the file a copy failed on.

        Args:
            error (OSError): The error of the copy, a ``shutil.Error`` for a folder.
            fallback (Path): The place to name when the error names none.

        Returns:
            str: The path of the file.
        """
        if isinstance(error, shutil.Error):
            failed = str(error.args[0][0][0])
        else:
            failed = str(error.filename if error.filename else fallback)
        self.logger.debug("The copy failed on %s.", failed)
        return failed

    def _put_back_lock(self, copy: Optional[Path]) -> None:
        """Put the lock back through a temporary file, or remove it when there was none.

        Args:
            copy (Optional[Path]): The copy of the lock, ``None`` when there was no lock.

        Raises:
            OSError: If the lock cannot be written or removed.
        """
        path = self.lock.location(self.root)
        if copy is None:
            path.unlink(missing_ok=True)
            self.logger.debug("Removed the lock %s.", path)
            return
        temporary = path.with_name(f"{path.name}.{uuid.uuid4().hex[:8]}.tmp")
        try:
            temporary.write_bytes(copy.read_bytes())
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        self.logger.debug("Put back the lock %s.", path)

    def _put_back_pack(self, target: Path, copy: Optional[Path]) -> None:
        """Replace a pack's folder by its copy, or remove it when there was none.

        Args:
            target (Path): The pack's folder.
            copy (Optional[Path]): The copy of the folder, ``None`` when there was no folder.

        Raises:
            OSError: If a folder cannot be moved. The folder found is then put back.
        """
        aside = target.parent / f".{target.name}.old-{uuid.uuid4().hex[:8]}"
        if target.exists():
            os.replace(target, aside)
        if copy is not None:
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                os.replace(copy, target)
            finally:
                if aside.exists() and not target.exists():
                    os.replace(aside, target)
        self.tree.discard(aside)
        self.logger.debug("Put back the pack folder %s.", target)

    ############################
    # Publicly Exposed Methods #
    ############################

    def take(self, pins: Sequence[PackPin]) -> None:
        """Copy the lock and the store folder of each pin into a new snapshot folder.

        Args:
            pins (Sequence[PackPin]): The pins of the packs that are about to change.

        Raises:
            SEWorkflowSnapshotFailed: If a copy fails, once the partial snapshot is removed.
        """
        self.discard()
        folder = self.root / ".hscaffold" / f"{self.FOLDER_PREFIX}{uuid.uuid4().hex[:8]}"
        current = self.lock.location(self.root)
        try:
            folder.mkdir(parents=True)
            self.folder = folder
            self.copies[current] = None
            if current.exists():
                copy = folder / current.name
                copy.write_bytes(current.read_bytes())
                self.copies[current] = copy
            for pin in pins:
                current = self.store.folder(pin.kind, pin.name)
                if current in self.copies:
                    continue
                self.copies[current] = None
                if current.exists():
                    copy = folder / pin.kind.value / pin.name
                    shutil.copytree(current, copy, symlinks=True)
                    self.copies[current] = copy
        except OSError as error:
            failed = self._failed_file(error, current)
            self.discard()
            self.logger.error("Cannot take the snapshot of %s: %s.", failed, type(error).__name__)
            raise SEWorkflowSnapshotFailed(
                f"Cannot copy {failed} into the snapshot.",
                "Check that you may read it and write to the project folder, then try again.",
            ) from error
        self.logger.info("Took a snapshot of %d items in %s.", len(self.copies), folder)

    def restore(self) -> None:
        """Put every recorded item back as it was, then remove the snapshot folder.

        Raises:
            SEWorkflowSnapshotFailed: If an item cannot be put back, once the others have been tried.
        """
        if self.folder is None:
            self.logger.debug("No snapshot to restore.")
            return
        lock = self.lock.location(self.root)
        failed: List[Path] = []
        cause: Optional[OSError] = None
        for target, copy in self.copies.items():
            try:
                if target == lock:
                    self._put_back_lock(copy)
                else:
                    self._put_back_pack(target, copy)
            except OSError as error:
                self.logger.warning("Cannot put back %s: %s.", target, type(error).__name__)
                failed.append(target)
                cause = error
        count = len(self.copies)
        self.discard()
        if failed:
            names = ", ".join(str(path) for path in failed)
            self.logger.error("Cannot restore the snapshot of %s.", names)
            raise SEWorkflowSnapshotFailed(
                f"Cannot put back {names}.",
                "Check that you may write to it, then restore it from version control.",
            ) from cause
        self.logger.info("Restored %d items from the snapshot.", count)

    def discard(self) -> None:
        """Remove the snapshot folder, if one was taken."""
        if self.folder is None:
            self.logger.debug("No snapshot to discard.")
            return
        self.tree.discard(self.folder)
        self.logger.info("Discarded the snapshot %s.", self.folder)
        self.folder = None
        self.copies = {}
