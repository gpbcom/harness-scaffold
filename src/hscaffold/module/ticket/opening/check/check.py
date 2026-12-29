from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.module.document.heading.heading import DocumentHeading


class TicketCheck:
    """The problems of a ``TICKET.md``: what a ticket states must be in the specifications, whose items it finds.

    Attributes:
        SECTIONS (ClassVar[Tuple[str, ...]]): The headings every ticket has, in their order.
        FRONT_ENDS (ClassVar[Tuple[str, ...]]): The texts that make a ticket a front-end one, by default.
        SCREENS (ClassVar[str]): The heading of the screens a front-end ticket lists.
        ROADMAP_FOLDER (ClassVar[str]): The roadmap folder, below the specifications folder.
        LINK (ClassVar[Pattern[str]]): A Markdown link, its target captured.
        ITEM (ClassVar[Pattern[str]]): A specification item ID, as a whole word.
        NUMBER (ClassVar[Pattern[str]]): The head of an ID and its trailing number.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the page templates, whose pages hold no item.
        NON_FUNCTIONAL_FOLDER (ClassVar[str]): The folder whose pages hold the ``NFR-`` IDs inside their text.
        specs (Path): The specifications folder, which may be absent.
        text_file (TextFile): The reader of the pages.
        heading (DocumentHeading): Compares headings by their words.
        front_ends (List[str]): The texts that make a ticket a front-end one.
        logger (Logger): The logger of the check.
        pages (Optional[Dict[str, Path]]): The page of each item ID, once the specifications are read.

    Notes:
        - It returns the problems and raises nothing: the callers decide.
        - The specifications are read at the first question about an item and kept.
    """

    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "## Roadmap",
        "## What it delivers",
        "## Specifications",
        "## Acceptance criteria",
        "## Out of scope",
    )
    FRONT_ENDS: ClassVar[Tuple[str, ...]] = ("frontend/",)
    SCREENS: ClassVar[str] = "## Screens touched"
    ROADMAP_FOLDER: ClassVar[str] = "00-vision/roadmap"
    LINK: ClassVar[Pattern[str]] = compile_pattern(r"\[[^\]]*\]\(([^)\s]+)\)")
    ITEM: ClassVar[Pattern[str]] = compile_pattern(
        r"(?<![A-Za-z0-9\-])"
        r"(?:(?:UC|FL|BR|E|S|REQ|I)-(?:F\d+|T\d{2})-\d+|NFR-[A-Z]+-\d+|D\d+|Q\d+)"
        r"(?![A-Za-z0-9])"
    )
    NUMBER: ClassVar[Pattern[str]] = compile_pattern(r"^(.*?)(\d+)$")
    TEMPLATES_FOLDER: ClassVar[str] = "_templates"
    NON_FUNCTIONAL_FOLDER: ClassVar[str] = "05-non-functional"

    def __init__(
        self,
        specs: Path,
        text_file: Optional[TextFile] = None,
        front_ends: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            specs (Path): The specifications folder, which may be absent.
            text_file (Optional[TextFile]): The reader to use, a new one when ``None``.
            front_ends (Optional[Sequence[str]]): The texts that make a ticket a front-end one,
                ``FRONT_ENDS`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.specs = specs
        self.text_file = text_file if text_file else TextFile()
        self.heading = DocumentHeading()
        self.front_ends: List[str] = list(self.FRONT_ENDS if front_ends is None else front_ends)
        self.logger = logger if logger else getLogger(__name__)
        self.pages: Optional[Dict[str, Path]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _sections(self, text: str) -> List[str]:
        """Give one problem for each missing section heading.

        Args:
            text (str): The ticket text.

        Returns:
            List[str]: The problems.
        """
        lines = [line.rstrip() for line in text.splitlines()]
        missing = [
            f"The section {heading} is missing."
            for heading in self.SECTIONS
            if not any(self.heading.same(line, heading) for line in lines)
        ]
        self.logger.debug("%d sections are missing.", len(missing))
        return missing

    def _order(self, text: str) -> List[str]:
        """Give one problem for each pair of sections that are out of order.

        Args:
            text (str): The ticket text.

        Returns:
            List[str]: The problems, by the later section of ``SECTIONS`` then by the earlier one.

        Notes:
            - A missing section takes no part: ``_sections`` reports it.
        """
        lines = [line.rstrip() for line in text.splitlines()]
        held: List[Tuple[str, int]] = []
        for heading in self.SECTIONS:
            for number, line in enumerate(lines):
                if self.heading.same(line, heading):
                    held.append((heading, number))
                    break
        problems = [
            f"The section {later} comes before the section {earlier}."
            for index, (later, later_line) in enumerate(held)
            for earlier, earlier_line in held[:index]
            if later_line < earlier_line
        ]
        self.logger.debug("%d pairs of sections are out of order.", len(problems))
        return problems

    def _screens(self, text: str) -> List[str]:
        """Give the problem of a front-end ticket that lists no screen and gives no reason.

        Args:
            text (str): The ticket text.

        Returns:
            List[str]: The problem, or nothing when the ticket names no front end or its screens section holds a line.
        """
        if not any(front_end in text for front_end in self.front_ends):
            return []
        lines = text.splitlines()
        listed: List[str] = []
        for number, line in enumerate(lines):
            if self.heading.same(line, self.SCREENS):
                for following in lines[number + 1 :]:
                    if following.startswith("## "):
                        break
                    if following.strip():
                        listed.append(following)
                break
        self.logger.debug("A front-end ticket holds %d lines about its screens.", len(listed))
        if listed:
            return []
        return [f"The ticket changes a front end but lists no screen under {self.SCREENS} and gives no reason."]

    def _links(self, text: str, folder: Path) -> Tuple[List[str], bool]:
        """Check the relative links and tell whether one leads to a specification page outside the roadmap.

        Args:
            text (str): The ticket text.
            folder (Path): The ticket's folder, from which the links are resolved.

        Returns:
            Tuple[List[str], bool]: The problems, and whether a specification page outside the roadmap is linked.
        """
        problems: List[str] = []
        linked = False
        specs = self.specs.resolve()
        roadmap = (specs / self.ROADMAP_FOLDER).resolve()
        for target in self.LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = (folder / target.split("#", 1)[0]).resolve()
            if not path.exists():
                problems.append(f"The link {target} leads to no file.")
            elif path.is_file() and path.is_relative_to(specs) and not path.is_relative_to(roadmap):
                linked = True
        self.logger.debug("Checked the links of a ticket, %d problems.", len(problems))
        return problems, linked

    def _item_range(self, first: str, last: str) -> List[str]:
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

    def _item_pages(self) -> Dict[str, Path]:
        """Read the specifications once and keep the page of each item ID.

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
            pages (Dict[str, Path]): The pages to complete.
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
        """Find the item IDs a text cites.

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
                items = self._item_range(match.group(0), following.group(0))
                index += 1
            for item in items:
                if item not in found:
                    found.append(item)
            index += 1
        self.logger.debug("A text cites %d items.", len(found))
        return found

    def page(self, item: str) -> Optional[Path]:
        """Give the page of an item ID.

        Args:
            item (str): The ID.

        Returns:
            Optional[Path]: The page, or ``None`` when no page holds the ID.
        """
        return self._item_pages().get(item)

    def missing(self, items: List[str]) -> List[str]:
        """Give the item IDs with no page.

        Args:
            items (List[str]): The IDs to look up.

        Returns:
            List[str]: The IDs with no page, in order.
        """
        absent = [item for item in items if self.page(item) is None]
        if absent:
            self.logger.debug("%d of %d items have no page.", len(absent), len(items))
        return absent

    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]:
        """Give the problems of a ticket text.

        Args:
            text (str): The ticket text.
            folder (Path): The ticket's folder, from which the links are resolved.
            specs (bool): Whether to check the IDs and the link to a specification page, or the sections and links only.

        Returns:
            List[str]: One sentence per problem, empty when the text is sound.
        """
        found = self._sections(text)
        link_problems, linked = self._links(text, folder)
        found.extend(link_problems)
        if specs:
            for item in self.missing(self.cited(text)):
                found.append(f"No specification page holds {item}.")
            if not linked:
                found.append("The ticket links to no specification page outside the roadmap.")
        found.extend(self._order(text))
        found.extend(self._screens(text))
        self.logger.debug("The ticket has %d problems.", len(found))
        return found
