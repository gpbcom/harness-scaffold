from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile


class SpecItemIndex:
    """The IDs of the specification items and the page that holds each, read once.

    Attributes:
        ITEM (ClassVar[Pattern[str]]): A specification item ID, as a whole word.
        NUMBER (ClassVar[Pattern[str]]): The head of an ID and its trailing number.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the page templates, left out of the index.
        NON_FUNCTIONAL_FOLDER (ClassVar[str]): The folder whose pages hold the ``NFR-`` IDs inside their text.
        specs (Path): The specifications folder, which may be absent.
        text_file (TextFile): The reader of the pages.
        logger (Logger): The logger of the index.
        pages (Optional[Dict[str, Path]]): The page of each ID, once the tree is read.

    Notes:
        - The tree is read at the first question and kept.
    """

    ITEM: ClassVar[Pattern[str]] = compile_pattern(
        r"(?<![A-Za-z0-9\-])"
        r"(?:(?:UC|FL|BR|E|S|REQ|I)-(?:F\d+|T\d{2})-\d+|NFR-[A-Z]+-\d+|D\d+|Q\d+)"
        r"(?![A-Za-z0-9])"
    )
    NUMBER: ClassVar[Pattern[str]] = compile_pattern(r"^(.*?)(\d+)$")
    TEMPLATES_FOLDER: ClassVar[str] = "_templates"
    NON_FUNCTIONAL_FOLDER: ClassVar[str] = "05-non-functional"

    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the index.

        Args:
            specs (Path): The specifications folder, which may be absent.
            text_file (Optional[TextFile]): The reader to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.specs = specs
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)
        self.pages: Optional[Dict[str, Path]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _range(self, first: str, last: str) -> List[str]:
        """Give the IDs from one to another of the same prefix and owner, or only the two.

        Args:
            first (str): The ID that opens the range.
            last (str): The ID that closes it.

        Returns:
            List[str]: Every ID of the range, or ``first`` and ``last`` when they share no head or are reversed.
        """
        low = self.NUMBER.match(first)
        high = self.NUMBER.match(last)
        if not low or not high or low.group(1) != high.group(1):
            return [first, last]
        start, stop = int(low.group(2)), int(high.group(2))
        if start >= stop:
            return [first, last]
        width = len(low.group(2))
        self.logger.debug("Expanding the range %s to %s.", first, last)
        return [f"{low.group(1)}{number:0{width}d}" for number in range(start, stop + 1)]

    def _read(self) -> Dict[str, Path]:
        """Read the tree once and keep the page of each ID.

        Returns:
            Dict[str, Path]: The page of each ID.
        """
        if self.pages is not None:
            return self.pages
        pages: Dict[str, Path] = {}
        if self.specs.is_dir():
            for path in sorted(self.specs.rglob("*.md")):
                relative = path.relative_to(self.specs)
                if self.TEMPLATES_FOLDER in relative.parts:
                    continue
                if relative.parts[0] == self.NON_FUNCTIONAL_FOLDER:
                    self._read_non_functional(path, pages)
                    continue
                stem = path.name.lower()
                for item in self.ITEM.findall(path.name.upper()):
                    if stem.startswith(item.lower() + "-") or stem == item.lower() + ".md":
                        pages.setdefault(item, path)
        self.logger.debug("Indexed %d specification items.", len(pages))
        self.pages = pages
        return pages

    def _read_non_functional(self, path: Path, pages: Dict[str, Path]) -> None:
        """Add the ``NFR-`` IDs a non-functional page holds.

        Args:
            path (Path): The page.
            pages (Dict[str, Path]): The index to complete.
        """
        try:
            text = self.text_file.read(path)
        except SETextFileUnreadable:
            self.logger.warning("The page %s cannot be read, its items are left out.", path)
            return
        for item in self.ITEM.findall(text):
            if item.startswith("NFR-"):
                pages.setdefault(item, path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def cited(self, text: str) -> List[str]:
        """Find the IDs a text cites.

        Args:
            text (str): The text to read.

        Returns:
            List[str]: The IDs, once each, in order of first citation, an ``X to Y`` range expanded.
        """
        found: List[str] = []
        matches = list(self.ITEM.finditer(text))
        index = 0
        while index < len(matches):
            match = matches[index]
            items = [match.group(0)]
            following = matches[index + 1] if index + 1 < len(matches) else None
            if following and text[match.end() : following.start()] == " to ":
                items = self._range(match.group(0), following.group(0))
                index += 1
            for item in items:
                if item not in found:
                    found.append(item)
            index += 1
        self.logger.debug("A text cites %d items.", len(found))
        return found

    def page(self, item: str) -> Optional[Path]:
        """Give the page of an ID.

        Args:
            item (str): The ID.

        Returns:
            Optional[Path]: The page, or ``None`` when no page holds the ID.
        """
        return self._read().get(item)

    def missing(self, items: List[str]) -> List[str]:
        """Give the IDs with no page.

        Args:
            items (List[str]): The IDs to look up.

        Returns:
            List[str]: The IDs with no page, in order.
        """
        absent = [item for item in items if self.page(item) is None]
        if absent:
            self.logger.debug("%d of %d items have no page.", len(absent), len(items))
        return absent
