from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.adoption.importer.item.item import ImportItem


class ImportedPage:
    """The part of a page that the import writes, between two markers.

    Attributes:
        PROPOSED (ClassVar[str]): The mark that follows an imported text (BR-F4-04).
        START (ClassVar[str]): The first line of the block, to format with the source ID.
        END (ClassVar[str]): The last line of the block.
        HEADING (ClassVar[str]): The start of the heading the block follows.
        logger (Logger): Logger instance.

    Notes:
        - **A block is replaced as a whole, and nothing else of the page is changed.**
        - **No content of a page is logged.**
    """

    PROPOSED: ClassVar[str] = "(Proposed)"
    START: ClassVar[str] = "<!-- hscaffold-import: {source_id} -->"
    END: ClassVar[str] = "<!-- /hscaffold-import -->"
    HEADING: ClassVar[str] = "## "

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the page writer.

        Args:
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _without_block(self, lines: List[str], source_id: str) -> List[str]:
        """Remove the block of a source ID, with the blank line that follows it.

        Args:
            lines (List[str]): The lines of the page.
            source_id (str): The source ID of the block.

        Returns:
            List[str]: The lines without the block, all of them when there is none.
        """
        start = self.START.format(source_id=source_id)
        if start not in lines:
            self.logger.debug("No previous block for the source ID %s.", source_id)
            return lines
        first = lines.index(start)
        if self.END not in lines[first:]:
            self.logger.warning("The block of the source ID %s has no end marker.", source_id)
            return lines
        last = lines.index(self.END, first) + 1
        if last < len(lines) - 1 and lines[last] == "":
            last += 1
        self.logger.debug("Removing the previous block of the source ID %s.", source_id)
        return lines[:first] + lines[last:]

    ############################
    # Publicly Exposed Methods #
    ############################

    def body(self, item: ImportItem) -> str:
        """Write the block of an item.

        Args:
            item (ImportItem): The item imported.

        Returns:
            str: The block, from its start marker to its end marker, without a final line end.
        """
        self.logger.debug("Writing the block of the source ID %s.", item.source_id)
        text_lines = item.text.split("\n")
        text_lines[-1] = f"{text_lines[-1]} {self.PROPOSED}"
        source = f"Source: `{item.file}`, line {item.line}, source ID `{item.source_id}`."
        lines = [self.START.format(source_id=item.source_id), *text_lines, source, self.END]
        return "\n".join(lines)

    def filled(self, page_text: str, item: ImportItem) -> str:
        """Put the block of an item as the first lines after the first second-level heading.

        Args:
            page_text (str): The text of the page.
            item (ImportItem): The item imported.

        Returns:
            str: The page with the block, replacing a previous block of the same source ID.
        """
        lines = self._without_block(page_text.split("\n"), item.source_id)
        block = self.body(item).split("\n")
        headings = [index for index, line in enumerate(lines) if line.startswith(self.HEADING)]
        if headings:
            head, rest = lines[: headings[0] + 1], lines[headings[0] + 1 :]
        else:
            self.logger.debug("The page has no second-level heading, the block goes at its end.")
            end = len(lines)
            while end > 0 and lines[end - 1] == "":
                end -= 1
            head, rest = lines[:end], lines[end:]
        while rest and rest[0] == "":
            rest = rest[1:]
        tail = ["", *rest] if rest else [""]
        return "\n".join([*head, "", *block, *tail])

    def is_current(self, page_text: str, item: ImportItem) -> bool:
        """Tell whether a page already holds the block of an item.

        Args:
            page_text (str): The text of the page.
            item (ImportItem): The item imported.

        Returns:
            bool: ``True`` when filling the page changes nothing.
        """
        return self.filled(page_text, item) == page_text
