from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Mapping, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.core.file.text.text import TextFile


class RuleDraftWrite:
    """The files of a new rule, all written or none, with the means to undo them.

    Attributes:
        text (TextFile): The writer of every file.
        previous (Dict[Path, Optional[bytes]]): The bytes of each file written, or ``None`` when it was created.
        folders (List[Path]): The folders created, the topmost of each chain first.
        logger (Logger): The logger of the write.

    Notes:
        - Bytes are kept, so that line ends come back as they were.
        - Only paths are logged, never a text.
    """

    def __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the write.

        Args:
            text (Optional[TextFile]): The writer to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.text = text if text else TextFile()
        self.previous: Dict[Path, Optional[bytes]] = {}
        self.folders: List[Path] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _note_folders(self, path: Path) -> None:
        """Remember the folders of a file that do not exist yet.

        Args:
            path (Path): The file about to be written.
        """
        missing: List[Path] = []
        folder = path.parent
        while not folder.exists() and folder not in self.folders:
            missing.append(folder)
            if folder.parent == folder:
                break
            folder = folder.parent
        self.folders.extend(reversed(missing))
        self.logger.debug("%d folders to create for %s.", len(missing), path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def apply(self, files: Mapping[Path, str]) -> None:
        """Write every text in order, or undo what was written.

        Args:
            files (Mapping[Path, str]): The text of each file.

        Raises:
            SETextFileError: When a file cannot be written, after the others are undone.
            OSError: When a file cannot be read or written, after the others are undone.
        """
        self.previous = {}
        self.folders = []
        for path, content in files.items():
            try:
                self._note_folders(path)
                before = path.read_bytes() if path.is_file() else None
                self.text.replace_text(path, content)
            except (SETextFileError, OSError) as error:
                self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
                self.undo()
                raise
            self.previous[path] = before
        self.logger.info("Wrote %d files.", len(self.previous))

    def undo(self) -> None:
        """Give back the replaced files, remove the created ones and the folders created when they are empty.

        Notes:
            - Safe before ``apply`` and when called twice: what it holds is forgotten once it is undone.
            - A failure of one step is logged at ``WARNING`` and the others go on.
        """
        for path, before in reversed(list(self.previous.items())):
            try:
                if before is None:
                    path.unlink(missing_ok=True)
                else:
                    self.text.replace(path, before)
            except (SETextFileError, OSError) as error:
                self.logger.warning("Could not undo %s: %s.", path, type(error).__name__)
                continue
            self.logger.warning("Undid %s.", path)
        for folder in reversed(self.folders):
            try:
                if folder.is_dir() and not any(folder.iterdir()):
                    folder.rmdir()
                    self.logger.warning("Removed the folder %s.", folder)
            except OSError as error:
                self.logger.warning("Could not remove %s: %s.", folder, type(error).__name__)
        self.previous = {}
        self.folders = []
