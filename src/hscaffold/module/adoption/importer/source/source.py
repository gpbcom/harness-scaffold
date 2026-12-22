from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.reading.reading import ImportReading
from hscaffold.module.adoption.importer.exception import SEImporterLayoutUnknown, SEImporterSourceUnreadable


class ImportSourceReader(ABC):
    """The reader of one layout of project (BMAD or OpenSpec), which only reads.

    Attributes:
        SOURCE (ClassVar[ImportSource]): The layout the reader reads.
        FOLDER (ClassVar[str]): The layout's folder, relative to the project root.
        logger (Logger): The logger of the reader.

    Notes:
        - **A reader never writes, renames or touches a file** (BR-F2-01).
        - Nothing is invented: only what the structure states is read (BR-F4-04).
    """

    SOURCE: ClassVar[ImportSource]
    FOLDER: ClassVar[str]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger of the reader.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ensure(self, root: Path) -> None:
        """Check that the layout is there.

        Args:
            root (Path): The project root.

        Raises:
            SEImporterLayoutUnknown: If the folder is missing or the layout's marker is not there.
        """
        if self.detect(root):
            self.logger.debug("Found the layout %s in %s.", self.SOURCE.value, self.FOLDER)
            return
        self.logger.error("The folder %s holds no %s layout.", self.FOLDER, self.SOURCE.value)
        raise SEImporterLayoutUnknown(
            f"The folder {self.FOLDER} is missing or its layout is unknown.",
            f'Use a project of a known layout, "{ImportSource.BMAD.value}" or "{ImportSource.OPENSPEC.value}".',
        )

    def _relative(self, root: Path, path: Path) -> str:
        """Write a path relative to the root, with ``/``.

        Args:
            root (Path): The project root.
            path (Path): The path below it.

        Returns:
            str: The relative POSIX path.
        """
        return path.relative_to(root).as_posix()

    def _text(self, root: Path, path: Path) -> str:
        """Read one file as UTF-8.

        Args:
            root (Path): The project root.
            path (Path): The file.

        Returns:
            str: The text of the file.

        Raises:
            SEImporterSourceUnreadable: If the file cannot be read as UTF-8.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", self._relative(root, path), type(error).__name__)
            raise SEImporterSourceUnreadable(
                f"The file {self._relative(root, path)} cannot be read as UTF-8.",
                "Save the file as UTF-8 and import again.",
            ) from error
        self.logger.debug("Read %s.", self._relative(root, path))
        return text

    def _whole_file_item(self, root: Path, path: Path, source_id: str, reason: str) -> ImportItem:
        """Build the item of a whole file that fits no page kind.

        Args:
            root (Path): The project root.
            path (Path): The file.
            source_id (str): The ID of the item.
            reason (str): Why the item is not imported.

        Returns:
            ImportItem: The item, on line 1, titled with the file name.
        """
        return ImportItem(
            source_id=source_id,
            kind=None,
            title=path.name,
            text=path.name,
            file=self._relative(root, path),
            line=1,
            reason=reason,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, root: Path) -> Path:
        """Give the layout's folder.

        Args:
            root (Path): The project root.

        Returns:
            Path: The folder below the root.
        """
        return root / self.FOLDER

    def detect(self, root: Path) -> bool:
        """Tell whether the layout's marker is there.

        Args:
            root (Path): The project root.

        Returns:
            bool: ``True`` when the layout's folder exists.
        """
        return self.folder(root).is_dir()

    @abstractmethod
    def read(self, root: Path) -> ImportReading:
        """Read the project, and decide nothing.

        Args:
            root (Path): The project root.

        Returns:
            ImportReading: What the source states.

        Raises:
            SEImporterLayoutUnknown: If the folder is missing or the layout is not found.
            SEImporterSourceUnreadable: If a file cannot be read as UTF-8.
        """
