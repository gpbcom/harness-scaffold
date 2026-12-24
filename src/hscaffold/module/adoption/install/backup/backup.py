from __future__ import annotations

# Standard library imports
import hashlib
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.module.adoption.install.exception import SEInstallBackupError


class InstallBackup:
    """The copies of the files an installation replaces, checked by SHA-256 (BR-F2-01).

    Attributes:
        FOLDER (ClassVar[str]): The folder of every backup, relative to the project root.
        root (Path): The project root.
        run_id (str): The identifier of the run, the name of its backup folder.
        copier (Callable[[Path, Path], None]): Copies the bytes of one file to another.
        logger (Logger): The logger of the backups.

    Notes:
        - **An original is only ever written by ``restore``**, and a backup is never removed.
        - **No content of a file is ever logged**, only paths, counts and type names.
    """

    FOLDER: ClassVar[str] = ".hscaffold/adoption/backups"

    def __init__(
        self,
        root: Path,
        run_id: str,
        copier: Optional[Callable[[Path, Path], None]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the backups of one run.

        Args:
            root (Path): The project root.
            run_id (str): The identifier of the run.
            copier (Optional[Callable[[Path, Path], None]]): Copies one file, ``shutil.copyfile`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.run_id = run_id
        self.copier: Callable[[Path, Path], None] = copier if copier else self._copy_bytes
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy_bytes(self, source: Path, target: Path) -> None:
        """Copy the bytes of one file, the default ``copier``.

        Args:
            source (Path): The file to copy.
            target (Path): The copy.
        """
        shutil.copyfile(source, target)

    def _digest(self, path: Path) -> str:
        """Compute the SHA-256 of the exact bytes of a file.

        Args:
            path (Path): The file.

        Returns:
            str: The digest, in lower-case hexadecimal.
        """
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def _copy_one(self, relative: str) -> ReportBackup:
        """Copy one file to its backup and check the copy.

        Args:
            relative (str): The file, relative to the project root.

        Returns:
            ReportBackup: The file, its copy and its SHA-256.

        Raises:
            SEInstallBackupError: If the file cannot be copied or read, or the copy differs from it.
        """
        source = self.root / relative
        target = self.root / self.path_of(relative)
        try:
            digest = self._digest(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            self.copier(source, target)
            copied = self._digest(target)
        except OSError as error:
            self.logger.error("Cannot back up %s: %s.", relative, type(error).__name__)
            raise SEInstallBackupError(
                f"Cannot back up {relative}: {type(error).__name__}.",
                "Check that the file can be read and the backup folder written, then run the command again.",
            ) from error
        if copied != digest:
            self.logger.error("The copy of %s differs from the original.", relative)
            raise SEInstallBackupError(
                f"The copy of {relative} differs from the original.",
                "Check the disk and that nothing else changes the file, then run the command again.",
            )
        self.logger.debug("Backed up %s.", relative)
        return ReportBackup(original=relative, backup=self.path_of(relative), sha256=digest)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self) -> str:
        """Give the backup folder of the run.

        Returns:
            str: The folder, relative to the project root, with ``/``.
        """
        return f"{self.FOLDER}/{self.run_id}"

    def path_of(self, relative: str) -> str:
        """Give the backup path of a file.

        Args:
            relative (str): The file, relative to the project root.

        Returns:
            str: Its backup, relative to the project root, with ``/``.
        """
        return f"{self.folder()}/{Path(relative).as_posix()}"

    def copy(self, paths: Sequence[str]) -> List[ReportBackup]:
        """Copy each file to its backup and check each copy.

        Args:
            paths (Sequence[str]): The files, relative to the project root.

        Returns:
            List[ReportBackup]: One backup per file, in the order given.

        Raises:
            SEInstallBackupError: If a copy or its hash check fails, the copies already made staying in place.
        """
        backups = [self._copy_one(relative) for relative in paths]
        self.logger.info("Backed up %d files in %s.", len(backups), self.folder())
        return backups

    def restore(self, backups: Sequence[ReportBackup]) -> List[str]:
        """Copy each backup back over its original.

        Args:
            backups (Sequence[ReportBackup]): The backups to put back.

        Returns:
            List[str]: The originals restored.

        Notes:
            - A backup that is missing or no longer has its SHA-256 is never copied over its original.
        """
        restored: List[str] = []
        for backup in backups:
            source = self.root / backup.backup
            target = self.root / backup.original
            try:
                if self._digest(source) != backup.sha256:
                    self.logger.warning("Cannot restore %s: its backup has changed.", backup.original)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                self.copier(source, target)
            except OSError as error:
                self.logger.warning("Cannot restore %s: %s.", backup.original, type(error).__name__)
                continue
            restored.append(backup.original)
        self.logger.info("Restored %d of %d files.", len(restored), len(backups))
        return restored
