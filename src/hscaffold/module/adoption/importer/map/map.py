from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.map.exception import SEInvalidImportMapException
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.module.adoption.importer.exception import SEImporterMapUnreadable


class ImportMapFile:
    """The import map of a source, ``.hscaffold/imports/<source>.json``, read and written.

    Attributes:
        FOLDER (ClassVar[str]): The folder of the maps, relative to the project root.
        SUFFIX (ClassVar[str]): The suffix of a map file.
        root (Path): The project root.
        logger (Logger): Logger instance.

    Notes:
        - **No content of a file is logged**, only paths.
    """

    FOLDER: ClassVar[str] = ".hscaffold/imports"
    SUFFIX: ClassVar[str] = ".json"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the file handler.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, source: ImportSource) -> Path:
        """Give the path of the map of a source.

        Args:
            source (ImportSource): The kind of project imported.

        Returns:
            Path: The path, which may not exist.
        """
        return self.root / self.FOLDER / f"{source.value}{self.SUFFIX}"

    def read(self, source: ImportSource) -> ImportMap:
        """Read the map of a source.

        Args:
            source (ImportSource): The kind of project imported.

        Returns:
            ImportMap: The map, an empty one of that source when the file is absent.

        Raises:
            SEImporterMapUnreadable: If the file is unreadable, is not UTF-8 JSON, is refused by the model or
                belongs to another source.
        """
        path = self.path(source)
        if not path.exists():
            self.logger.debug("No import map at %s, starting an empty one.", path)
            return ImportMap(source=source)
        try:
            data = json.loads(TextFile().read(path))
            import_map = ImportMap.model_validate(data)
        except (SETextFileUnreadable, ValueError, ValidationError, SEInvalidImportMapException) as error:
            self.logger.error("Cannot read the import map %s: %s.", path, type(error).__name__)
            raise SEImporterMapUnreadable(
                f"Cannot read the import map {path}.",
                "Fix the file, or delete it to import again from the start.",
            ) from error
        if import_map.source != source:
            self.logger.error("The import map %s is of the source %s.", path, import_map.source.value)
            raise SEImporterMapUnreadable(
                f"The import map {path} is of the source {import_map.source.value}, not {source.value}.",
                "Move the file to its own source, or delete it.",
            )
        self.logger.info("Read the import map %s.", path)
        return import_map

    def write(self, import_map: ImportMap) -> Path:
        """Write a map, leaving the file as it is when it holds the same bytes.

        Args:
            import_map (ImportMap): The map to write.

        Returns:
            Path: The file written.
        """
        path = self.path(import_map.source)
        text = json.dumps(
            import_map.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False
        )
        TextFile().replace_text(path, text + "\n")
        self.logger.info("Wrote the import map %s.", path)
        return path
