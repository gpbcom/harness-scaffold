from __future__ import annotations

# Standard library imports
import re
from collections import Counter
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.model.module.adoption.importer.plan.plan import ImportPlan
from hscaffold.model.module.adoption.importer.reading.reading import ImportReading
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.adoption.importer.page.page import ImportedPage
from hscaffold.module.spec.exception import SESpecKindUnknown
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog


class ImportPlanner:
    """The decision of what an import does with each item it read, which writes nothing.

    Attributes:
        FUNCTIONAL_PATTERN (ClassVar[str]): The pattern of the name of a capability folder.
        TECHNICAL_PATTERN (ClassVar[str]): The pattern of the name of a technical capability folder.
        root (Path): The project root.
        folder (str): The specifications folder, relative to the root.
        catalog(SpecKindCatalog): The catalogue of the kinds of page.
        logger (Logger): Logger instance.

    Notes:
        - **No file is written**, and no content of a page is logged.
    """

    FUNCTIONAL_PATTERN: ClassVar[str] = r"^f0*([1-9][0-9]*)-"
    TECHNICAL_PATTERN: ClassVar[str] = r"^t([0-9]{2})-"

    def __init__(
        self,
        root: Path,
        folder: Optional[str] = None,
        catalog: Optional[SpecKindCatalog] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the planner.

        Args:
            root (Path): The project root.
            folder (Optional[str]): The specifications folder, ``SpecFlow.DEFAULT_FOLDER`` when ``None``.
            catalog(Optional[SpecKindCatalog]): The kinds, a new catalogue when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.folder = folder if folder is not None else SpecFlow.DEFAULT_FOLDER
        self.catalog = catalog if catalog else SpecKindCatalog()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refused(self, item: ImportItem, reason: str) -> ImportItem:
        """Mark an item as not imported.

        Args:
            item (ImportItem): The item.
            reason (str): The sentence that says why.

        Returns:
            ImportItem: A copy of the item with its reason.
        """
        self.logger.debug("The item %s is not imported.", item.source_id)
        return item.model_copy(update={"reason": reason})

    def _known(self, item: ImportItem) -> Optional[SpecKind]:
        """Find the kind of an item.

        Args:
            item (ImportItem): The item, whose kind is not ``None``.

        Returns:
            Optional[SpecKind]: The kind, or ``None`` when the catalogue does not know its code.
        """
        try:
            return self.catalog.find(item.kind or "")
        except SESpecKindUnknown:
            self.logger.warning("The kind code %s is not known.", item.kind)
            return None

    def _page_state(self, item: ImportItem, import_map: ImportMap, page_id: str) -> Optional[str]:
        """Compare the page that took an item with the item.

        Args:
            item (ImportItem): The item.
            import_map (ImportMap): The map of the earlier imports.
            page_id (str): The ID of the page that took the item.

        Returns:
            Optional[str]: ``"current"`` or ``"differs"``, or ``None`` when the page is missing or unreadable.
        """
        path = self.root / next((entry.value for entry in import_map.pages if entry.key == page_id), "")
        if not path.is_file():
            self.logger.warning("The page %s is missing.", path)
            return None
        try:
            text = TextFile().read(path)
        except SETextFileUnreadable:
            self.logger.warning("The page %s cannot be read.", path)
            return None
        return "current" if ImportedPage().is_current(text, item) else "differs"

    def _classify(self, item: ImportItem, import_map: ImportMap, plan: Dict[str, List[ImportItem]]) -> None:
        """Place one item with a kind, once its source ID is known to be unique, in a list of the plan.

        Args:
            item (ImportItem): The item.
            import_map (ImportMap): The map of the earlier imports.
            plan (Dict[str, List[ImportItem]]): The lists of the plan being built, by name.
        """
        self.logger.debug("Classifying the item %s.", item.source_id)
        kind = self._known(item)
        if kind is None:
            plan["not_imported"].append(self._refused(item, f"No page kind {item.kind} is known."))
            return
        owner = self.owner(kind)
        if kind.owner != SpecOwnerKind.NONE and owner is None:
            reason = f"No single owner folder of {kind.section} takes a page of kind {kind.code}."
            plan["not_imported"].append(self._refused(item, reason))
            return
        page_id = import_map.page_of(item.source_id)
        if page_id is None:
            plan["create"].append(item.model_copy(update={"owner": owner}))
            return
        match self._page_state(item, import_map, page_id):
            case None:
                plan["not_imported"].append(self._refused(item, f"The page {page_id} that took it is missing."))
            case "current":
                plan["unchanged"].append(item)
            case _:
                plan["replace"].append(item)

    ############################
    # Publicly Exposed Methods #
    ############################

    def owner(self, kind: SpecKind) -> Optional[str]:
        """Find the only owner folder that holds a kind.

        Args:
            kind (SpecKind): The kind of page.

        Returns:
            Optional[str]: ``F<n>`` or ``T<nn>``, or ``None`` when there is no such folder, several, or the kind
                takes no owner.
        """
        match kind.owner:
            case SpecOwnerKind.FUNCTIONAL:
                pattern, letter = self.FUNCTIONAL_PATTERN, "F"
            case SpecOwnerKind.TECHNICAL:
                pattern, letter = self.TECHNICAL_PATTERN, "T"
            case _:
                return None
        section = self.root / self.folder / kind.section
        found: List[str] = []
        for candidate in sorted(section.iterdir()) if section.is_dir() else []:
            matched = re.match(pattern, candidate.name)
            target = candidate / kind.folder if kind.folder else candidate
            if matched and target.is_dir():
                found.append(f"{letter}{matched.group(1)}")
        if len(found) != 1:
            self.logger.debug("%d owner folders of %s hold the kind %s.", len(found), kind.section, kind.code)
            return None
        self.logger.debug("The owner of the kind %s is %s.", kind.code, found[0])
        return found[0]

    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan:
        """Decide what the import does with each item, in reading order.

        Args:
            reading (ImportReading): What the source states.
            import_map (ImportMap): The map of the earlier imports.

        Returns:
            ImportPlan: The plan, which writes nothing.
        """
        counts = Counter(item.source_id for item in reading.items)
        lists: Dict[str, List[ImportItem]] = {"create": [], "replace": [], "unchanged": [], "not_imported": []}
        for item in reading.items:
            if item.kind is None:
                lists["not_imported"].append(item)
            elif counts[item.source_id] > 1:
                lists["not_imported"].append(self._refused(item, f"The source ID {item.source_id} is used twice."))
            else:
                self._classify(item, import_map, lists)
        self.logger.info(
            "Planned %d to create, %d to replace, %d unchanged and %d not imported.",
            len(lists["create"]),
            len(lists["replace"]),
            len(lists["unchanged"]),
            len(lists["not_imported"]),
        )
        return ImportPlan(source=reading.source, changes=reading.changes, **lists)
