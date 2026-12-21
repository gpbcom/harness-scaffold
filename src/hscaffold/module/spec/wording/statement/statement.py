from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.module.spec.tree.document.document import SpecDocument


class SpecStatementReader:
    """Split a page into its prose statements, each with the line it starts on.

    Attributes:
        LIST_MARKER (ClassVar[str]): The pattern of the marker that opens a list item.
        QUOTE_MARKER (ClassVar[str]): The pattern of the marker that opens a quoted line.
        TABLE_ROW (ClassVar[str]): The pattern of a table row.
        SENTENCE_END (ClassVar[str]): The pattern of the gap between two sentences.
        logger (Logger): The logger of the reader.
    """

    LIST_MARKER: ClassVar[str] = r"^\s*(?:[-*+]|\d+[.)])\s+"
    QUOTE_MARKER: ClassVar[str] = r"^\s*>\s?"
    TABLE_ROW: ClassVar[str] = r"^\s*\|"
    SENTENCE_END: ClassVar[str] = r"(?<=[.!?])\s+(?=\S)"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skipped(self, document: SpecDocument) -> Set[str]:
        """List the stripped lines that are no prose.

        Args:
            document (SpecDocument): The page.

        Returns:
            Set[str]: The breadcrumb and the footer, when the page has them.
        """
        found = {document.breadcrumb(), document.footer()}
        found.discard(None)
        self.logger.debug("Skipping %d navigation lines of %s.", len(found), document.relative)
        return {line.strip() for line in found if line is not None}

    def _clean(self, line: str) -> str:
        """Remove the list and quote markers of a line, and replace its links by their text.

        Args:
            line (str): The line.

        Returns:
            str: The stripped text.
        """
        text = re.sub(self.LIST_MARKER, "", line, count=1)
        text = re.sub(self.QUOTE_MARKER, "", text, count=1)
        cleaned = re.sub(SpecDocument.LINK_IN_TEXT, r"\1", text.strip())
        self.logger.debug("Cleaned a line of %d characters.", len(cleaned))
        return cleaned

    def _line_at(self, starts: List[Tuple[int, int]], offset: int) -> int:
        """Find the line that holds an offset of a joined paragraph.

        Args:
            starts (List[Tuple[int, int]]): The offset and the line number of the start of each line.
            offset (int): The offset of the first character of a sentence.

        Returns:
            int: The line number of the last line that starts at or before the offset.
        """
        return [line for position, line in starts if position <= offset][-1]

    def _paragraphs(self, document: SpecDocument) -> List[List[Tuple[int, str]]]:
        """Group the prose lines of a page into paragraphs.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[List[Tuple[int, str]]]: The line number and the cleaned text of each line of each paragraph.
        """
        heading_lines = {line for line, _, _ in document.headings()}
        skipped = self._skipped(document)
        paragraphs: List[List[Tuple[int, str]]] = []
        open_paragraph = False
        for number, line in enumerate(document.masked.split("\n"), start=1):
            stripped = line.strip()
            if not stripped or number in heading_lines or re.match(self.TABLE_ROW, line) or stripped in skipped:
                open_paragraph = False
                continue
            if not open_paragraph or re.match(self.LIST_MARKER, line):
                paragraphs.append([])
                open_paragraph = True
            paragraphs[-1].append((number, self._clean(line)))
        self.logger.debug("Found %d paragraphs in %s.", len(paragraphs), document.relative)
        return paragraphs

    ############################
    # Publicly Exposed Methods #
    ############################

    def statements(self, document: SpecDocument) -> List[Tuple[int, str]]:
        """Split a page into its prose statements.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[Tuple[int, str]]: The line where each statement starts and its text, in page order.
        """
        found: List[Tuple[int, str]] = []
        for lines in self._paragraphs(document):
            joined = " ".join(text for _, text in lines)
            starts: List[Tuple[int, int]] = []
            offset = 0
            for number, text in lines:
                starts.append((offset, number))
                offset += len(text) + 1
            splits = list(re.finditer(self.SENTENCE_END, joined))
            bounds = [0] + [match.end() for match in splits]
            ends = [match.start() for match in splits] + [len(joined)]
            for begin, end in zip(bounds, ends, strict=True):
                sentence = joined[begin:end].strip()
                if sentence:
                    found.append((self._line_at(starts, begin), sentence))
        self.logger.debug("Read %d statements of %s.", len(found), document.relative)
        return found

    def words(self, text: str) -> int:
        """Count the words of a text.

        Args:
            text (str): The text.

        Returns:
            int: The number of tokens that hold at least one letter or digit.
        """
        count = sum(1 for token in text.split() if any(char.isalnum() for char in token))
        self.logger.debug("Counted %d words.", count)
        return count
