from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.reading.reading import ImportReading
from hscaffold.module.adoption.importer.source.source import ImportSourceReader


class BmadReader(ImportSourceReader):
    """The reader of a BMAD project, its PRD, brief, architecture and stories.

    Attributes:
        SOURCE (ClassVar[ImportSource]): The BMAD layout.
        FOLDER (ClassVar[str]): The BMAD folder, ``docs``.
        PRD (ClassVar[str]): The PRD file, relative to the folder.
        BRIEFS (ClassVar[List[str]]): The brief files, the first one present is read.
        ARCHITECTURE (ClassVar[str]): The architecture file, relative to the folder.
        STORIES (ClassVar[str]): The stories folder, relative to the folder.
        REQUIREMENT_PATTERN (ClassVar[str]): A ``FR<n>`` or ``NFR<n>`` line.
        EPIC_PATTERN (ClassVar[str]): An epic heading.
        STORY_PATTERN (ClassVar[str]): The start of a story file name, ``<epic>.<story>.``.
        ROADMAP_REASON (ClassVar[str]): Why a roadmap row is not imported.
        BRIEF_REASON (ClassVar[str]): Why a brief is not imported.
        ARCHITECTURE_REASON (ClassVar[str]): Why the architecture is not imported.
        logger (Logger): The logger of the reader.
    """

    SOURCE: ClassVar[ImportSource] = ImportSource.BMAD
    FOLDER: ClassVar[str] = "docs"
    PRD: ClassVar[str] = "prd.md"
    BRIEFS: ClassVar[List[str]] = ["project-brief.md", "brief.md"]
    ARCHITECTURE: ClassVar[str] = "architecture.md"
    STORIES: ClassVar[str] = "stories"
    REQUIREMENT_PATTERN: ClassVar[str] = r"^(?:- )?((?:NFR|FR)\d+): (.+)$"
    EPIC_PATTERN: ClassVar[str] = r"^## (Epic (\d+)\b.*)$"
    STORY_PATTERN: ClassVar[str] = r"^(\d+)\.(\d+)\."
    ROADMAP_REASON: ClassVar[str] = "A roadmap row is not a page of the specifications."
    BRIEF_REASON: ClassVar[str] = "No page kind takes a project brief: an agent is needed to split it."
    ARCHITECTURE_REASON: ClassVar[str] = (
        "An agent is needed to split the architecture into technical pages and decisions."
    )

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

    def _prd_items(self, root: Path) -> List[ImportItem]:
        """Read the requirements and the epics of the PRD.

        Args:
            root (Path): The project root.

        Returns:
            List[ImportItem]: The requirement items in line order, then the epic items.
        """
        path = self.folder(root) / self.PRD
        lines = self._text(root, path).splitlines()
        file = self._relative(root, path)
        requirements: List[ImportItem] = []
        epics: List[ImportItem] = []
        for number, line in enumerate(lines, start=1):
            found = re.match(self.REQUIREMENT_PATTERN, line.strip())
            epic = re.match(self.EPIC_PATTERN, line.strip())
            if found:
                requirements.append(self._requirement(found.group(1), found.group(2), file, number))
            elif epic:
                epics.append(self._epic(epic.group(2), epic.group(1), file, number))
        self.logger.debug("Found %d requirements and %d epics in %s.", len(requirements), len(epics), file)
        return requirements + epics

    def _requirement(self, source_id: str, text: str, file: str, line: int) -> ImportItem:
        """Build the item of one requirement line.

        Args:
            source_id (str): ``FR<n>`` or ``NFR<n>``.
            text (str): The statement.
            file (str): The PRD, relative to the root.
            line (int): The line of the requirement.

        Returns:
            ImportItem: The item, a business rule for ``FR`` and a requirement for ``NFR``.
        """
        kind = "req" if source_id.startswith("NFR") else "br"
        self.logger.debug("The line %d of %s is a %s.", line, file, kind)
        return ImportItem(source_id=source_id, kind=kind, title=text, text=text, file=file, line=line)

    def _epic(self, number: str, heading: str, file: str, line: int) -> ImportItem:
        """Build the item of one epic heading.

        Args:
            number (str): The epic's number.
            heading (str): The heading, without its ``##``.
            file (str): The PRD, relative to the root.
            line (int): The line of the heading.

        Returns:
            ImportItem: The item, with no kind.
        """
        return ImportItem(
            source_id=f"epic-{number}",
            kind=None,
            title=heading,
            text=heading,
            file=file,
            line=line,
            reason=self.ROADMAP_REASON,
        )

    def _brief_items(self, root: Path) -> List[ImportItem]:
        """Read the project brief, when there is one.

        Args:
            root (Path): The project root.

        Returns:
            List[ImportItem]: The item of the first brief file present, or none.
        """
        for name in self.BRIEFS:
            path = self.folder(root) / name
            if path.is_file():
                return [self._whole_file_item(root, path, "brief", self.BRIEF_REASON)]
        self.logger.debug("There is no project brief.")
        return []

    def _architecture_items(self, root: Path) -> List[ImportItem]:
        """Read the architecture, when there is one.

        Args:
            root (Path): The project root.

        Returns:
            List[ImportItem]: The item of the architecture file, or none.
        """
        path = self.folder(root) / self.ARCHITECTURE
        if not path.is_file():
            self.logger.debug("There is no architecture file.")
            return []
        return [self._whole_file_item(root, path, "architecture", self.ARCHITECTURE_REASON)]

    def _story_id(self, path: Path) -> str:
        """Give the source ID of a story file.

        Args:
            path (Path): The story file.

        Returns:
            str: ``story-<epic>.<story>``, or ``story-<file stem>`` when the name has no numbers.
        """
        found = re.match(self.STORY_PATTERN, path.name)
        if found:
            return f"story-{found.group(1)}.{found.group(2)}"
        self.logger.debug("The story %s has no epic and story numbers.", path.name)
        return f"story-{path.stem}"

    def _story_items(self, root: Path) -> List[ImportItem]:
        """Read the story files.

        Args:
            root (Path): The project root.

        Returns:
            List[ImportItem]: One item per story file, sorted by file name.
        """
        folder = self.folder(root) / self.STORIES
        paths = sorted(folder.glob("*.md")) if folder.is_dir() else []
        self.logger.debug("Found %d stories.", len(paths))
        return [self._whole_file_item(root, path, self._story_id(path), self.ROADMAP_REASON) for path in paths]

    ############################
    # Publicly Exposed Methods #
    ############################

    def detect(self, root: Path) -> bool:
        """Tell whether the project is a BMAD one.

        Args:
            root (Path): The project root.

        Returns:
            bool: ``True`` when the PRD is a file.
        """
        return (self.folder(root) / self.PRD).is_file()

    def read(self, root: Path) -> ImportReading:
        """Read the BMAD project.

        Args:
            root (Path): The project root.

        Returns:
            ImportReading: The items of the PRD, brief, architecture and stories, and no change.

        Raises:
            SEImporterLayoutUnknown: If the PRD is missing.
            SEImporterSourceUnreadable: If a file cannot be read as UTF-8.
        """
        self._ensure(root)
        items = (
            self._prd_items(root) + self._brief_items(root) + self._architecture_items(root) + self._story_items(root)
        )
        self.logger.info("Read %d items from %s.", len(items), self.FOLDER)
        return ImportReading(source=self.SOURCE, items=items, changes=[])
