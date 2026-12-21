from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.tree.document.document import SpecDocument


class SpecChangePage:
    """The text of a living page, read and transformed by a change, with no file written.

    Attributes:
        WITHDRAWN (ClassVar[str]): The status of a withdrawn page, read from the document icon list.
        LINE_END (ClassVar[str]): The end of every line of a text this class returns.
        logger (Logger): The logger of the page operations.

    Notes:
        - A text this class returns has its lines ended by a line feed.
    """

    WITHDRAWN: ClassVar[str] = DocumentIcons().badge("out-of-scope", "withdrawn")
    LINE_END: ClassVar[str] = "\n"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the page operations.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rule_index(self, document: SpecDocument) -> Optional[int]:
        """Find the line of the rule that starts the footer.

        Args:
            document (SpecDocument): The page.

        Returns:
            Optional[int]: The index of the rule, or ``None`` when the page has no footer.
        """
        if document.footer() is None:
            return None
        filled = [index for index, line in enumerate(document.lines) if line.strip()]
        self.logger.debug("Found the footer rule of %s at line %d.", document.relative, filled[-2] + 1)
        return filled[-2]

    def _body_range(self, document: SpecDocument) -> range:
        """Find the lines of the body, from the heading to the last filled line before the footer.

        Args:
            document (SpecDocument): The page.

        Returns:
            range: The indexes of the lines of the body.
        """
        start = document.title_line - 1
        rule = self._rule_index(document)
        end = len(document.lines) if rule is None else rule
        while end > start + 1 and not document.lines[end - 1].strip():
            end -= 1
        self.logger.debug("Found the body of %s in %d lines.", document.relative, end - start)
        return range(start, end)

    def _joined(self, lines: List[str]) -> str:
        """Join lines into a text that ends with a line end.

        Args:
            lines (List[str]): The lines.

        Returns:
            str: The text.
        """
        return self.LINE_END.join(lines) + self.LINE_END

    ############################
    # Publicly Exposed Methods #
    ############################

    def body(self, document: SpecDocument) -> str:
        """Read the body of a page, from its heading to before its footer.

        Args:
            document (SpecDocument): The page.

        Returns:
            str: The lines from the ``# `` heading to before the ``---`` rule of the footer, stripped.
        """
        lines = [document.lines[index] for index in self._body_range(document)]
        self.logger.debug("Read a body of %d lines from %s.", len(lines), document.relative)
        return self.LINE_END.join(lines).strip()

    def digest(self, document: SpecDocument) -> str:
        """Compute the digest of the body of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            str: ``sha256:`` and the SHA-256 of the UTF-8 body.
        """
        digest = TextFile().digest(self.body(document).encode("utf-8"))
        self.logger.debug("Computed the digest of %s.", document.relative)
        return digest

    def replaced(self, document: SpecDocument, item: SpecChangeItem) -> str:
        """Replace the body of a page by the text of an item.

        Args:
            document (SpecDocument): The page.
            item (SpecChangeItem): The item holding the new text.

        Returns:
            str: The page with the new body, the text before the heading and the footer kept, and the last part of the
                breadcrumb turned into the new heading.
        """
        body = self._body_range(document)
        lines = list(document.lines)
        if document.breadcrumb() is not None:
            first = next(index for index, line in enumerate(lines) if line.strip())
            parts = lines[first].split(SpecPageNavigation.SEPARATOR)
            parts[-1] = item.heading.removeprefix(SpecChangeItem.HEADING_START)
            lines[first] = SpecPageNavigation.SEPARATOR.join(parts)
        result = lines[: body.start] + item.text.split(self.LINE_END) + lines[body.stop :]
        self.logger.info("Replaced the body of %s.", document.relative)
        return self._joined(result)

    def withdrawn(self, document: SpecDocument) -> str:
        """Mark a page as withdrawn.

        Args:
            document (SpecDocument): The page.

        Returns:
            str: The page with its status line set to the withdrawn status, added below the heading when there is none.
        """
        lines = list(document.lines)
        status = f"{SpecPageTemplate.STATUS_PREFIX} {self.WITHDRAWN}"
        for index, line in enumerate(document.structural_lines):
            if line.startswith(SpecPageTemplate.STATUS_PREFIX):
                lines[index] = status
                self.logger.info("Withdrew %s.", document.relative)
                return self._joined(lines)
        heading = document.title_line - 1
        lines[heading + 1 : heading + 1] = ["", status]
        self.logger.info("Withdrew %s with a new status line.", document.relative)
        return self._joined(lines)

    def relabelled(self, text: str, file_name: str, label: str) -> str:
        """Change the label of the footer links to a file.

        Args:
            text (str): The text of the page.
            file_name (str): The file the links point to.
            label (str): The new label.

        Returns:
            str: The text with the label of the footer links to ``file_name`` changed, or the text unchanged when the
                footer has none.
        """
        lines = text.split("\n")
        filled = [index for index, line in enumerate(lines) if line.strip()]
        if len(filled) < 2 or lines[filled[-2]].strip() != SpecPageNavigation.RULE:
            return text
        pattern = rf"\[[^\]]*\]\({re.escape(file_name)}\)"
        lines[filled[-1]] = re.sub(pattern, f"[{label}]({file_name})".replace("\\", "\\\\"), lines[filled[-1]])
        self.logger.debug("Relabelled the links to %s.", file_name)
        return "\n".join(lines)
