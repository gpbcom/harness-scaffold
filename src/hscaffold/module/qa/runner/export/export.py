from __future__ import annotations

# Standard library imports
import hashlib
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.qa.runner.enums import IncidentReason
from hscaffold.module.qa.runner.exception import SEQaRunnerIsolationAborted


class SpecExport:
    """Export the specification folder read-only, checked by checksum, refusing code files and links.

    Attributes:
        FILE_MODE (int): The mode of an exported file, ``0o444``.
        FOLDER_MODE (int): The mode of an exported folder, ``0o555``.
        WRITABLE_FOLDER_MODE (int): The mode a folder gets before it is removed, ``0o755``.
        WRITABLE_FILE_MODE (int): The mode a file gets before it is removed, ``0o644``.
        code_extensions (List[str]): The lower-cased suffixes of the source-code files that are refused.
        logger (Logger): The logger of the export.
    """

    FILE_MODE: int = 0o444
    FOLDER_MODE: int = 0o555
    WRITABLE_FOLDER_MODE: int = 0o755
    WRITABLE_FILE_MODE: int = 0o644

    def __init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None:
        """Create the export.

        Args:
            code_extensions (Sequence[str]): The suffixes of source-code files, such as ``.py``.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.code_extensions = [extension.lower() for extension in code_extensions]
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entries(self, folder: Path) -> List[Tuple[Path, Path]]:
        """List the files and links below a folder, sorted by relative path.

        Args:
            folder (Path): The folder to walk.

        Returns:
            List[Tuple[Path, Path]]: The pairs of relative path and absolute path.

        Notes:
            - Folders that are symbolic links are listed as one link and never followed.
        """
        entries = [
            (path.relative_to(folder), path) for path in folder.rglob("*") if path.is_symlink() or path.is_file()
        ]
        entries.sort(key=lambda entry: entry[0].parts)
        self.logger.debug("Found %d files below %s.", len(entries), folder)
        return entries

    def _make_writable(self, folder: Path) -> None:
        """Make a folder and everything below it writable.

        Args:
            folder (Path): The folder to open up.
        """
        folder.chmod(self.WRITABLE_FOLDER_MODE)
        for path in folder.rglob("*"):
            if path.is_symlink():
                continue
            path.chmod(self.WRITABLE_FOLDER_MODE if path.is_dir() else self.WRITABLE_FILE_MODE)
        self.logger.debug("Made %s writable.", folder)

    ############################
    # Publicly Exposed Methods #
    ############################

    def checksum(self, folder: Path) -> str:
        """Compute the checksum of a folder, the same on every system.

        Args:
            folder (Path): The folder to hash.

        Returns:
            str: 64 lower-case hexadecimal characters.
        """
        lines = [
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {relative.as_posix()}\n"
            for relative, path in self._entries(folder)
        ]
        digest = hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()
        self.logger.debug("Checksummed %d files of %s.", len(lines), folder)
        return digest

    def build(self, source: Path, target: Path) -> str:
        """Copy the specification folder read-only, after checking every file.

        Args:
            source (Path): The specification folder.
            target (Path): The export folder, which must not exist yet.

        Returns:
            str: The checksum of the export.

        Raises:
            SEQaRunnerIsolationAborted: If a file is source code or a symbolic link, or the target exists.
        """
        entries = self._entries(source)
        for relative, path in entries:
            if path.is_symlink() or relative.suffix.lower() in self.code_extensions:
                self.logger.error("Isolation aborted (%s) at %s.", IncidentReason.CODE_FILE.value, relative.as_posix())
                raise SEQaRunnerIsolationAborted(
                    f"The specification holds a code file or a link: {relative.as_posix()}.",
                    "Remove it from the specification folder and run again.",
                    IncidentReason.CODE_FILE,
                    path=relative.as_posix(),
                )
        if target.exists():
            self.logger.error("The export folder %s already exists.", target)
            raise SEQaRunnerIsolationAborted(
                f"The export folder already exists: {target}.",
                "Remove it or choose another folder.",
                IncidentReason.CODE_FILE,
            )
        target.mkdir(parents=True)
        for directory in sorted(item for item in source.rglob("*") if item.is_dir()):
            (target / directory.relative_to(source)).mkdir(parents=True, exist_ok=True)
        for relative, path in entries:
            shutil.copyfile(path, target / relative)
            (target / relative).chmod(self.FILE_MODE)
        for directory in sorted(
            (item for item in target.rglob("*") if item.is_dir()), key=lambda item: len(item.parts), reverse=True
        ):
            directory.chmod(self.FOLDER_MODE)
        target.chmod(self.FOLDER_MODE)
        self.logger.info("Exported %d files to %s.", len(entries), target)
        return self.checksum(target)

    def verify(self, folder: Path, expected: str) -> None:
        """Check that a folder still has the expected checksum.

        Args:
            folder (Path): The export folder.
            expected (str): The checksum returned by ``build``.

        Raises:
            SEQaRunnerIsolationAborted: If the checksum differs.
        """
        if self.checksum(folder) != expected:
            self.logger.error("Isolation aborted (%s) at %s.", IncidentReason.CHECKSUM_MISMATCH.value, folder)
            raise SEQaRunnerIsolationAborted(
                f"The export changed during the run: {folder}.",
                "Discard the run and export again.",
                IncidentReason.CHECKSUM_MISMATCH,
            )
        self.logger.debug("The checksum of %s matches.", folder)

    def remove(self, folder: Path) -> None:
        """Make the export writable again and delete it.

        Args:
            folder (Path): The export folder.
        """
        if not folder.exists():
            self.logger.debug("Nothing to remove at %s.", folder)
            return
        self._make_writable(folder)
        shutil.rmtree(folder)
        self.logger.info("Removed %s.", folder)
