from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, List, Optional, TypeVar

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable

EntryT = TypeVar("EntryT")


class ProgressEntryReader:
    """Read the entries of a run that may change or disappear while the report reads them.

    Attributes:
        logger (Logger): The logger of the reader.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger of the reader.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _sub_folders(self, folder: Path) -> List[Path]:
        """List the sub-folders of a folder.

        Args:
            folder (Path): The folder to list.

        Returns:
            List[Path]: The sub-folders, sorted.

        Raises:
            OSError: When the folder cannot be listed.
        """
        found = sorted(child for child in folder.iterdir() if child.is_dir())
        self.logger.debug("Found %d sub-folders in %s.", len(found), folder)
        return found

    def _modification_time(self, path: Path) -> datetime:
        """Read the modification time of a path.

        Args:
            path (Path): The path to look at.

        Returns:
            datetime: The modification time, in UTC.

        Raises:
            OSError: When the path cannot be looked at.
        """
        moment = datetime.fromtimestamp(path.stat().st_mtime, UTC)
        self.logger.debug("%s was modified at %s.", path, moment)
        return moment

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, entry: str, reader: Callable[[], EntryT]) -> Optional[EntryT]:
        """Read one entry, leaving it out when it changed while it was read.

        Args:
            entry (str): The name of the entry, as the warning gives it.
            reader (Callable[[], EntryT]): What reads the entry.

        Returns:
            Optional[EntryT]: What the reader returned, or ``None`` when the entry is left out.
        """
        try:
            value = reader()
        except (OSError, SEJournalUnreadable) as error:
            self.logger.warning("Left out %s: it changed while the report read it (%s).", entry, type(error).__name__)
            return None
        self.logger.debug("Read %s.", entry)
        return value

    def folders(self, folder: Path) -> List[Path]:
        """List the sub-folders of a folder that may disappear.

        Args:
            folder (Path): The folder to list.

        Returns:
            List[Path]: The sub-folders, sorted, or none when the folder is gone.
        """
        found = self.read(str(folder), partial(self._sub_folders, folder))
        self.logger.debug("Listed the folders of %s.", folder)
        return found if found else []

    def text(self, path: Path) -> Optional[str]:
        """Read the UTF-8 text of a file that may disappear.

        Args:
            path (Path): The file to read.

        Returns:
            Optional[str]: The text, or ``None`` when the file is left out.
        """
        value = self.read(str(path), partial(path.read_text, encoding="utf-8"))
        self.logger.debug("Asked for the text of %s.", path)
        return value

    def modified_at(self, path: Path) -> Optional[datetime]:
        """Read the modification time of a file that may disappear.

        Args:
            path (Path): The file to look at.

        Returns:
            Optional[datetime]: The modification time in UTC, or ``None`` when the file is left out.
        """
        moment = self.read(str(path), partial(self._modification_time, path))
        self.logger.debug("Asked for the modification time of %s.", path)
        return moment
