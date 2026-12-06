from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.managed.texts.text_file import TextFile


class GitIgnoreFile:
    """The ``.gitignore`` of a project, where the exceptions of a tool's folder are listed.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file, at the root of the project.
        text_file (TextFile): The reader and writer of the file.
        logger (Logger): The logger of the file.

    Notes:
        - **The team's own lines are never removed, reordered or changed**: missing entries are appended.
        - Only counts and paths are logged, never the content of the file.
    """

    FILE_NAME: ClassVar[str] = ".gitignore"

    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the file handler.

        Args:
            text_file (Optional[TextFile]): The reader and writer to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, root: Path) -> str:
        """Read the file, or an empty text when it is absent.

        Args:
            root (Path): The root of the project.

        Returns:
            str: The text of the file.
        """
        path = root / self.FILE_NAME
        if not path.exists():
            self.logger.debug("No %s in %s.", self.FILE_NAME, root)
            return ""
        return self.text_file.read(path)

    def _is_listed(self, text: str, entry: str) -> bool:
        """Tell whether a line of a text equals an entry, or the entry anchored with a slash.

        Args:
            text (str): The text of the file.
            entry (str): The entry to look for.

        Returns:
            bool: True when a line, stripped, is the entry or its anchored form.
        """
        self.logger.debug("Looking for an entry in a text of %d characters.", len(text))
        wanted = (entry, "/" + entry)
        return any(line.strip() in wanted for line in text.split("\n"))

    ############################
    # Publicly Exposed Methods #
    ############################

    def lists(self, root: Path, entry: str) -> bool:
        """Tell whether the file lists an entry, without writing.

        Args:
            root (Path): The root of the project.
            entry (str): The entry to look for.

        Returns:
            bool: True when a line, stripped, equals the entry or ``/`` and the entry.

        Raises:
            SETextFileUnreadable: If the existing file cannot be read.
        """
        listed = self._is_listed(self._read(root), entry)
        self.logger.debug("Entry listed in %s: %s.", root, listed)
        return listed

    def ensure(self, root: Path, entries: Sequence[str]) -> bool:
        """Append the entries that are not listed yet, in order, and write only when one is missing.

        Args:
            root (Path): The root of the project.
            entries (Sequence[str]): The entries that must be listed.

        Returns:
            bool: True when the file was written.

        Raises:
            SETextFileUnreadable: If the existing file cannot be read.
            SETextFileUnwritable: If the file cannot be written.
        """
        text = self._read(root)
        missing: List[str] = []
        for entry in entries:
            if not self._is_listed(text, entry) and entry not in missing:
                missing.append(entry)
        self.logger.debug("%d of %d entries are missing.", len(missing), len(entries))
        if not missing:
            return False
        if text and not text.endswith("\n"):
            text += "\n"
        text += "".join(entry + "\n" for entry in missing)
        self.text_file.write(root / self.FILE_NAME, text)
        self.logger.info("Appended %d entries to %s in %s.", len(missing), self.FILE_NAME, root)
        return True
