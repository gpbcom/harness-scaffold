from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.enums import DocumentIconGroup


class DocumentIconLegend:
    """Write the legend of the document icon list as Markdown tables.

    Attributes:
        GROUP_TITLES (ClassVar[Dict[DocumentIconGroup, str]]): The title of each group.
        GROUP_ORDER (ClassVar[List[DocumentIconGroup]]): The groups in the order they are written.
        logger (Logger): The logger of the class.
    """

    GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]] = {
        DocumentIconGroup.STATE: "States",
        DocumentIconGroup.KIND: "Kinds of item",
        DocumentIconGroup.SECTION: "Sections",
        DocumentIconGroup.NAVIGATION: "Navigation",
    }
    GROUP_ORDER: ClassVar[List[DocumentIconGroup]] = [
        DocumentIconGroup.STATE,
        DocumentIconGroup.KIND,
        DocumentIconGroup.SECTION,
        DocumentIconGroup.NAVIGATION,
    ]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, catalog: DocumentIconCatalog) -> str:
        """Write the legend of a catalogue.

        Args:
            catalog(DocumentIconCatalog): The list to write.

        Returns:
            str: One table per group that has entries, separated by a blank line, with no trailing line end.
        """
        blocks: List[str] = []
        for group in self.GROUP_ORDER:
            rows = [f"| {entry.icon} | {', '.join(entry.words)} |" for entry in catalog.icons if entry.group == group]
            if rows:
                head = [f"**{self.GROUP_TITLES[group]}**", "", "| Icon | Meaning |", "|---|---|"]
                blocks.append("\n".join(head + rows))
        self.logger.debug("Wrote the legend of %d groups.", len(blocks))
        return "\n\n".join(blocks)
