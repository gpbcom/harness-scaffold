from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.modules.lifecycle.exceptions import SELifecycleBackupFailed


class BackupFolder:
    """Copy the hand-edited files of a scope before they are replaced or removed.

    Attributes:
        FOLDER (ClassVar[str]): The backups folder, relative to the scope root.
        scope_root (Path): The root of the scope.
        logger (Logger): The logger of the folder.

    Notes:
        - **The content of a file is never logged**, only paths and counts.
    """

    FOLDER: ClassVar[str] = ".hscaffold/backups"

    def __init__(self, scope_root: Path, logger: Optional[Logger] = None) -> None:
        """Create the backup folder of a scope.

        Args:
            scope_root (Path): The root of the scope.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.scope_root = scope_root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def save(self, paths: Sequence[str], stamp: str) -> Path:
        """Copy each file, byte for byte, under the folder of the stamp.

        Args:
            paths (Sequence[str]): The paths of the files, relative to the scope root.
            stamp (str): The name of the backup folder, such as a UTC timestamp.

        Returns:
            Path: The folder of the stamp, which is created only when there is something to copy.

        Raises:
            SELifecycleBackupFailed: If a file cannot be read or a copy cannot be written.
        """
        folder = self.scope_root / self.FOLDER / stamp
        for path in paths:
            target = folder / path
            try:
                content = (self.scope_root / path).read_bytes()
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            except OSError as error:
                self.logger.error("Cannot back up %s: %s.", path, type(error).__name__)
                raise SELifecycleBackupFailed(
                    f"Cannot back up {path}.",
                    "Check that the file exists and that the backups folder is writable.",
                ) from error
            self.logger.debug("Backed up %s.", path)
        self.logger.info("Backed up %d files.", len(paths))
        return folder
