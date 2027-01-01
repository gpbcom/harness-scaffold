from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.pack.importer.importer import NameImporters


class ImporterScanner(ABC):
    """The scanner of a language pack that lists the files importing each public name, an optional interface.

    Attributes:
        PACK_ID (ClassVar[str]): The id of the language pack the scanner serves.
        logger (Logger): Logger of the scanner.
    """

    PACK_ID: ClassVar[str]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the scanner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]:
        """List each public name defined in a file held by one of the paths, with the files that import it.

        Args:
            root (Path): The tree whose files are read for imports.
            paths (Sequence[str]): The files and folders whose names are listed, relative to the tree.

        Returns:
            List[NameImporters]: The names and their importers, sorted by name.
        """
