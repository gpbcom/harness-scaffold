from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.reading.reading import ImportReading
from hscaffold.module.adoption.importer.source.source import ImportSourceReader


class OpenSpecReader(ImportSourceReader):
    """The reader of an OpenSpec project, its specifications and its changes.

    Attributes:
        SOURCE (ClassVar[ImportSource]): The OpenSpec layout.
        FOLDER (ClassVar[str]): The OpenSpec folder, ``openspec``.
        SPECS (ClassVar[str]): The specifications folder, relative to the folder.
        CHANGES (ClassVar[str]): The changes folder, relative to the folder.
        ARCHIVE (ClassVar[str]): The archived changes folder, which is left out.
        SPEC_FILE (ClassVar[str]): The name of a capability's file.
        REQUIREMENT_PREFIX (ClassVar[str]): The start of a requirement heading.
        SECTIONS (ClassVar[Dict[str, str]]): The delta sections, by heading, to the kind of delta.
        NO_TEXT_REASON (ClassVar[str]): Why a requirement with no text is not imported.
        NO_DELTA_REASON (ClassVar[str]): Why a change with no delta is not imported.
        logger (Logger): The logger of the reader.
    """

    SOURCE: ClassVar[ImportSource] = ImportSource.OPENSPEC
    FOLDER: ClassVar[str] = "openspec"
    SPECS: ClassVar[str] = "specs"
    CHANGES: ClassVar[str] = "changes"
    ARCHIVE: ClassVar[str] = "archive"
    SPEC_FILE: ClassVar[str] = "spec.md"
    REQUIREMENT_PREFIX: ClassVar[str] = "### Requirement: "
    SECTIONS: ClassVar[Dict[str, str]] = {
        "## ADDED Requirements": "added",
        "## MODIFIED Requirements": "modified",
        "## REMOVED Requirements": "removed",
    }
    NO_TEXT_REASON: ClassVar[str] = "The requirement states no text."
    NO_DELTA_REASON: ClassVar[str] = "The change states no added, modified or removed requirement."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger of the reader.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _requirements(self, text: str) -> List[Tuple[str, int, str]]:
        """Find the requirements of a specification file.

        Args:
            text (str): The text of the file.

        Returns:
            List[Tuple[str, int, str]]: The name, 1-based line and statement of each requirement.
        """
        found: List[Tuple[str, int, str]] = []
        for number, line in enumerate(text.splitlines(), start=1):
            if line.startswith(self.REQUIREMENT_PREFIX):
                found.append((line[len(self.REQUIREMENT_PREFIX) :].strip(), number, ""))
            elif found and not line.startswith("#") and line.strip():
                name, start, statement = found[-1]
                found[-1] = (name, start, f"{statement}\n{line.strip()}" if statement else line.strip())
        self.logger.debug("Found %d requirement headings.", len(found))
        return found

    def _capabilities(self, folder: Path) -> List[Path]:
        """List the capability files below a specifications folder.

        Args:
            folder (Path): The folder holding one folder per capability.

        Returns:
            List[Path]: The ``spec.md`` files, sorted by capability.
        """
        if not folder.is_dir():
            self.logger.debug("There is no folder %s.", folder.name)
            return []
        return [path / self.SPEC_FILE for path in sorted(folder.iterdir()) if (path / self.SPEC_FILE).is_file()]

    def _item(self, root: Path, path: Path, name: str, line: int, text: str) -> ImportItem:
        """Build the item of one requirement.

        Args:
            root (Path): The project root.
            path (Path): The capability's file.
            name (str): The requirement's name.
            line (int): The line of its heading.
            text (str): Its statement, empty when it states none.

        Returns:
            ImportItem: The item, a business rule when it has a statement.
        """
        return ImportItem(
            source_id=f"{path.parent.name}/{name}",
            kind="br" if text else None,
            title=name,
            text=text if text else name,
            file=self._relative(root, path),
            line=line,
            reason=None if text else self.NO_TEXT_REASON,
        )

    def _spec_items(self, root: Path) -> List[ImportItem]:
        """Read the requirements of every capability.

        Args:
            root (Path): The project root.

        Returns:
            List[ImportItem]: One item per requirement, by capability then file order.
        """
        items: List[ImportItem] = []
        for path in self._capabilities(self.folder(root) / self.SPECS):
            for name, line, text in self._requirements(self._text(root, path)):
                items.append(self._item(root, path, name, line, text))
        self.logger.debug("Found %d requirements.", len(items))
        return items

    def _delta(self, root: Path, change: Path) -> Dict[str, List[str]]:
        """Read the delta sections of a change.

        Args:
            root (Path): The project root.
            change (Path): The change's folder.

        Returns:
            Dict[str, List[str]]: The requirement IDs under ``added``, ``modified`` and ``removed``.
        """
        delta: Dict[str, List[str]] = {"added": [], "modified": [], "removed": []}
        for path in self._capabilities(change / self.SPECS):
            section = ""
            for line in self._text(root, path).splitlines():
                if line.startswith("## "):
                    section = self.SECTIONS.get(line.strip(), "")
                elif section and line.startswith(self.REQUIREMENT_PREFIX):
                    delta[section].append(f"{path.parent.name}/{line[len(self.REQUIREMENT_PREFIX) :].strip()}")
        self.logger.debug("The change %s holds %d deltas.", change.name, sum(len(ids) for ids in delta.values()))
        return delta

    def _change_folders(self, root: Path) -> List[Path]:
        """List the live changes.

        Args:
            root (Path): The project root.

        Returns:
            List[Path]: The change folders but the archive, sorted.
        """
        folder = self.folder(root) / self.CHANGES
        if not folder.is_dir():
            self.logger.debug("There is no changes folder.")
            return []
        return [path for path in sorted(folder.iterdir()) if path.is_dir() and path.name != self.ARCHIVE]

    def _empty_change_item(self, root: Path, change: Path) -> ImportItem:
        """Build the item of a change that states no delta.

        Args:
            root (Path): The project root.
            change (Path): The change's folder.

        Returns:
            ImportItem: The item, with no kind.
        """
        return ImportItem(
            source_id=f"change/{change.name}",
            kind=None,
            title=change.name,
            text=change.name,
            file=self._relative(root, change),
            line=1,
            reason=self.NO_DELTA_REASON,
        )

    def _read_changes(self, root: Path, reading: Tuple[List[ImportItem], List[ImportedChange]]) -> None:
        """Read the live changes into the items and the changes.

        Args:
            root (Path): The project root.
            reading (Tuple[List[ImportItem], List[ImportedChange]]): The items and changes lists to fill.
        """
        items, changes = reading
        for change in self._change_folders(root):
            delta = self._delta(root, change)
            if any(delta.values()):
                changes.append(ImportedChange(name=change.name, file=self._relative(root, change), **delta))
            else:
                self.logger.debug("The change %s states no delta.", change.name)
                items.append(self._empty_change_item(root, change))

    ############################
    # Publicly Exposed Methods #
    ############################

    def detect(self, root: Path) -> bool:
        """Tell whether the project is an OpenSpec one.

        Args:
            root (Path): The project root.

        Returns:
            bool: ``True`` when ``openspec/specs`` or ``openspec/changes`` is a folder.
        """
        folder = self.folder(root)
        found = (folder / self.SPECS).is_dir() or (folder / self.CHANGES).is_dir()
        self.logger.debug("The OpenSpec marker is %s.", "there" if found else "missing")
        return found

    def read(self, root: Path) -> ImportReading:
        """Read the OpenSpec project.

        Args:
            root (Path): The project root.

        Returns:
            ImportReading: The requirements as items and the changes as deltas.

        Raises:
            SEImporterLayoutUnknown: If neither ``specs`` nor ``changes`` is a folder.
            SEImporterSourceUnreadable: If a file cannot be read as UTF-8.
        """
        self._ensure(root)
        items = self._spec_items(root)
        changes: List[ImportedChange] = []
        self._read_changes(root, (items, changes))
        self.logger.info("Read %d items and %d changes from %s.", len(items), len(changes), self.FOLDER)
        return ImportReading(source=self.SOURCE, items=items, changes=changes)
