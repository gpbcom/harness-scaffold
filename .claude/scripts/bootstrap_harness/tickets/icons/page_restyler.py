from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.markdown.markdown_anchors import MarkdownAnchors
from bootstrap_harness.markdown.markdown_heading_words import MarkdownHeadingWords
from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.models.exceptions import SEIconPageKindUnknown
from bootstrap_harness.tickets.icons.models.icon_entry import IconEntry


class PageRestyler:
    """Restyle a Markdown page with the icons of the list, changing only icons and anchor tags.

    Attributes:
        KINDS (Tuple[str, ...]): The kinds of page, ``spec`` and ``ticket``.
        CATEGORY_TITLE (str): The category of the title of a ticket page.
        CATEGORY_HEADING (str): The category of a level-1 or level-2 heading.
        CATEGORY_STATE (str): The category of a ``**Status:**``, ``**Plan:**`` or ``**Push:**`` line.
        CATEGORY_ITEM (str): The category of a listed item or table cell that opens with a link.
        FENCE (re.Pattern[str]): The opening or closing line of a fenced code block.
        STATE (re.Pattern[str]): A state line, with its label and its value.
        ITEM (re.Pattern[str]): A bullet or a table cell that opens with a link, in three parts.
        icons (IconList): The list of icons.
        words (MarkdownHeadingWords): Reads the words and the icon of a heading.
        anchors (MarkdownAnchors): Makes the anchor of a heading's words.
        logger (Logger): Logger instance.

    Notes:
        - The words, the IDs and the link targets **never** change.
        - Fenced code, HTML comments and headings of level 3 and deeper are never touched.
        - ``restyle`` is idempotent.
    """

    KINDS: ClassVar[Tuple[str, ...]] = ("spec", "ticket")
    CATEGORY_TITLE: ClassVar[str] = "title"
    CATEGORY_HEADING: ClassVar[str] = "heading"
    CATEGORY_STATE: ClassVar[str] = "state"
    CATEGORY_ITEM: ClassVar[str] = "item"
    FENCE: ClassVar[re.Pattern[str]] = re.compile(r"^ {0,3}(```|~~~)")
    STATE: ClassVar[re.Pattern[str]] = re.compile(r"^(\*\*(?:Status|Plan|Push):\*\* )(.*)$")
    ITEM: ClassVar[re.Pattern[str]] = re.compile(r"^(\s*- |\s*\|\s*)\[([^\]]+)\](\(.*)$")

    def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None:
        """Create the restyler.

        Args:
            icons (IconList): The list of icons.
            logger (Optional[Logger]): Logger instance.
        """
        self.icons = icons
        self.words = MarkdownHeadingWords()
        self.anchors = MarkdownAnchors()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_kind(self, kind: str) -> None:
        """Refuse a kind of page that is neither ``spec`` nor ``ticket``.

        Args:
            kind (str): The kind of page.

        Raises:
            SEIconPageKindUnknown: When the kind is unknown.
        """
        if kind not in self.KINDS:
            self.logger.error("Unknown kind of page %r.", kind)
            raise SEIconPageKindUnknown(f"Unknown kind of page {kind!r}. Must be one of {', '.join(self.KINDS)}.")

    def _split_icon(self, text: str) -> Tuple[str, str]:
        """Split a text into its leading icon of the list, and the rest.

        Args:
            text (str): The text, without anchor tags.

        Returns:
            Tuple[str, str]: The icon, empty when there is none, and the text after it.

        Notes:
            - Any leading icon is split off, a legacy one too, so that the entry's icon replaces it.
        """
        icon = self.words.icon(text)
        if icon:
            return icon, text[len(icon) :].lstrip()
        return "", text

    def _id_of(self, words: str) -> str:
        """Return the first token of a text, without a trailing colon.

        Args:
            words (str): The text.

        Returns:
            str: The token, empty for an empty text.
        """
        tokens = words.split()
        return tokens[0].rstrip(":") if tokens else ""

    def _body(self, line: str) -> Tuple[str, List[str], str, str]:
        """Split a heading line into its marks, its anchor tags, its icon and its words.

        Args:
            line (str): A heading line.

        Returns:
            Tuple[str, List[str], str, str]: The marks, the tags, the icon of the list and the words.
        """
        found = self.words.HEADING.match(line)
        marks = found.group(1) if found else ""
        rest = found.group(2) if found else line
        tags = self.words.ANCHOR.findall(rest)
        icon, words = self._split_icon(self.words.ANCHOR.sub("", rest).strip())
        return marks, tags, icon, words

    def _lines(self, text: str) -> List[Tuple[str, str]]:
        """Split a text into its lines and their endings.

        Args:
            text (str): The text.

        Returns:
            List[Tuple[str, str]]: Each line without its ending, and its ending.
        """
        lines = []
        for raw in text.splitlines(keepends=True):
            body = raw.rstrip("\r\n")
            lines.append((body, raw[len(body) :]))
        return lines

    def _restyle_heading(self, line: str, category: str, ids: Set[str], linked: Set[str]) -> str:
        """Restyle one heading line.

        Args:
            line (str): The heading line.
            category (str): ``title`` or ``heading``.
            ids (Set[str]): The ids the page holds, which grows when a tag is added.
            linked (Set[str]): The words-only anchors the pages link to.

        Returns:
            str: The restyled line, or the line itself when it has no entry.
        """
        entry = self.entry_of(line, category)
        if entry is None:
            return line
        marks, tags, _, words = self._body(line)
        slug = self.anchors.slug(words)
        if slug in linked and slug not in ids:
            tags = [f'<a id="{slug}"></a>', *tags]
            ids.add(slug)
            self.logger.debug("Added the anchor %s.", slug)
        return f"{marks} {''.join(tags)}{entry.icon} {words}"

    def _restyle_state(self, line: str) -> str:
        """Restyle one state line.

        Args:
            line (str): The state line.

        Returns:
            str: The line with the icon of its state, or itself when the state has no entry.
        """
        found = self.STATE.match(line)
        if not found:
            return line
        value = found.group(2)
        tail = value[len(value.rstrip()) :]
        _, words = self._split_icon(value.strip())
        entry = self.icons.for_state(words)
        if entry is None:
            return line
        return f"{found.group(1)}{entry.icon} {words}{tail}"

    def _restyle_item(self, line: str) -> str:
        """Restyle one listed item or table cell that opens with a link.

        Args:
            line (str): The line.

        Returns:
            str: The line with the icon of its kind in the link text, or itself when it has no kind.
        """
        found = self.ITEM.match(line)
        if not found:
            return line
        _, words = self._split_icon(found.group(2))
        entry = self.icons.for_kind(self._id_of(words))
        if entry is None:
            return line
        return f"{found.group(1)}[{entry.icon} {words}]{found.group(3)}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self, text: str, kind: str) -> List[Tuple[int, str]]:
        """Return the lines the restyler may change, with their category.

        Args:
            text (str): The page.
            kind (str): ``spec`` or ``ticket``.

        Returns:
            List[Tuple[int, str]]: The index of each line, and its category.

        Raises:
            SEIconPageKindUnknown: When the kind is unknown.

        Notes:
            - Lines inside a fenced block or an HTML comment, and headings of level 3 and deeper, are left out.
            - The title of a ``ticket`` page is its first level-1 heading.
        """
        self._check_kind(kind)
        found: List[Tuple[int, str]] = []
        fence = ""
        in_comment = False
        titled = False
        for index, (line, _) in enumerate(self._lines(text)):
            opening = self.FENCE.match(line)
            if fence:
                fence = "" if opening and opening.group(1) == fence else fence
                continue
            if opening:
                fence = opening.group(1)
                continue
            if in_comment:
                in_comment = "-->" not in line
                continue
            if line.lstrip().startswith("<!--"):
                in_comment = "-->" not in line
                continue
            level = self.words.level(line)
            if level in (1, 2):
                is_title = kind == "ticket" and level == 1 and not titled
                titled = titled or level == 1
                found.append((index, self.CATEGORY_TITLE if is_title else self.CATEGORY_HEADING))
            elif self.STATE.match(line):
                found.append((index, self.CATEGORY_STATE))
            elif self.ITEM.match(line):
                found.append((index, self.CATEGORY_ITEM))
        self.logger.debug("Found %d lines to judge.", len(found))
        return found

    def entry_of(self, line: str, category: str) -> Optional[IconEntry]:
        """Return the entry a heading line takes.

        Args:
            line (str): The heading line.
            category (str): ``title`` or ``heading``.

        Returns:
            Optional[IconEntry]: The entry of the list, or None.

        Notes:
            - The title of a ticket page takes the ``ticket`` entry, an ID-led heading the entry of its kind, and
              any other heading the entry of its words.
        """
        _, _, _, words = self._body(line)
        if category == self.CATEGORY_TITLE:
            return IconEntry("ticket", "", self.icons.icon_of("ticket"), ())
        return self.icons.for_kind(self._id_of(words)) or self.icons.for_heading(words)

    def restyle(self, text: str, kind: str, linked: Set[str]) -> str:
        """Restyle a page.

        Args:
            text (str): The page.
            kind (str): ``spec`` or ``ticket``.
            linked (Set[str]): The words-only anchors that links target in this page.

        Returns:
            str: The restyled page.

        Raises:
            SEIconPageKindUnknown: When the kind is unknown.
        """
        lines = self._lines(text)
        ids = set(self.anchors.ID_ANCHOR.findall(text))
        handlers: Dict[int, str] = {}
        for index, category in self.scopes(text, kind):
            handlers[index] = category
        out: List[str] = []
        for index, (line, ending) in enumerate(lines):
            category = handlers.get(index, "")
            if category in (self.CATEGORY_TITLE, self.CATEGORY_HEADING):
                line = self._restyle_heading(line, category, ids, linked)
            elif category == self.CATEGORY_STATE:
                line = self._restyle_state(line)
            elif category == self.CATEGORY_ITEM:
                line = self._restyle_item(line)
            out.append(line + ending)
        self.logger.info("Restyled a page of %d lines.", len(lines))
        return "".join(out)
