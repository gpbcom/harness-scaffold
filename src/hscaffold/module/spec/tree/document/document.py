from __future__ import annotations

# Standard library imports
import re
from bisect import bisect_right
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation


class SpecDocument:
    """One page of the specifications, read once and parsed for the checks.

    Attributes:
        README (ClassVar[str]): The name of a folder README.
        CONTENTS (ClassVar[str]): The heading of the Contents of a folder README.
        ARROW (ClassVar[str]): The icon that opens the link of a footer.
        MERMAID (ClassVar[str]): The language of a diagram fence.
        COMMENT_PREFIX (ClassVar[str]): The start of a line of a Mermaid comment.
        FENCE_OPEN (ClassVar[str]): The pattern of the line that opens a code fence.
        FENCE_CLOSE (ClassVar[str]): The pattern of the line that closes a code fence.
        HEADING (ClassVar[str]): The pattern of a heading line.
        HEADING_CLOSING (ClassVar[str]): The pattern of the closing hashes of a heading.
        COMMENT (ClassVar[str]): The pattern of an HTML comment.
        INLINE_CODE (ClassVar[str]): The pattern of an inline code span.
        INLINE_LINK (ClassVar[str]): The pattern of the target of an inline link or an image.
        REFERENCE (ClassVar[str]): The pattern of a reference definition.
        HTML_ANCHOR (ClassVar[str]): The pattern of an HTML anchor and its ``id`` or ``name``.
        LINK_IN_TEXT (ClassVar[str]): The pattern of a link inside a heading.
        NOT_BREAK (ClassVar[str]): The pattern of a character that is no line break.
        path (Path): The file of the page.
        relative (str): The path of the page below the specifications folder, with ``/``.
        text (str): The text of the page, as read.
        lines (List[str]): The lines of the page, without their endings.
        masked (str): The text with code fences, inline code and HTML comments replaced by spaces.
        structural (str): The text with code fences and HTML comments replaced by spaces.
        blocks (List[Tuple[int, int, str]]): The first line, the last line and the language of each code fence.
        offsets (List[int]): The offset in ``masked`` of the start of each line.
        structural_lines (List[str]): The lines of ``structural``, without their endings.
        heading_items (List[Tuple[int, int, str]]): The line, the level and the text of each heading.
        link_items (List[Tuple[int, str]]): The line and the target of each link.
        anchor_set (Optional[Set[str]]): The anchors, once computed.
        logger (Logger): The logger of the document.
    """

    README: ClassVar[str] = "README.md"
    CONTENTS: ClassVar[str] = "## Contents"
    ARROW: ClassVar[str] = SpecPageNavigation.UP.split()[0]
    MERMAID: ClassVar[str] = "mermaid"
    COMMENT_PREFIX: ClassVar[str] = "%%"
    FENCE_OPEN: ClassVar[str] = r"^ {0,3}(`{3,}|~{3,})[ \t]*([^`\s]*)"
    FENCE_CLOSE: ClassVar[str] = r"^ {0,3}(`{3,}|~{3,})[ \t]*$"
    HEADING: ClassVar[str] = r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$"
    HEADING_CLOSING: ClassVar[str] = r"(?:^|[ \t]+)#+$"
    COMMENT: ClassVar[str] = r"<!--.*?-->"
    INLINE_CODE: ClassVar[str] = r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)"
    INLINE_LINK: ClassVar[str] = (
        r"\]\(\s*(?:<(?P<angle>[^<>\n]*)>|(?P<bare>(?:[^\s()<]|\((?:[^\s()]|\([^\s()]*\))*\))*))"
        r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
    )
    REFERENCE: ClassVar[str] = r"^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(?:<(?P<angle>[^<>\n]*)>|(?P<bare>\S+))"
    HTML_ANCHOR: ClassVar[str] = r"<a\s[^>]*?\b(?:id|name)\s*=\s*[\"']([^\"']+)[\"']"
    LINK_IN_TEXT: ClassVar[str] = r"!?\[([^\]]*)\]\([^)]*\)"
    NOT_BREAK: ClassVar[str] = r"[^\r\n]"

    def __init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None:
        """Parse the text of one page.

        Args:
            path (Path): The file of the page.
            relative (str): The path of the page below the specifications folder, with ``/``.
            text (str): The text of the page.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.path = path
        self.relative = relative
        self.text = text
        pieces = text.split("\n")
        self.lines = [piece.removesuffix("\r") for piece in pieces]
        if self.lines and self.lines[-1] == "":
            self.lines.pop()
        self.blocks = self._fences()
        covered = {index for first, last, _ in self.blocks for index in range(first - 1, min(last, len(pieces)))}
        fenced = "\n".join(
            re.sub(self.NOT_BREAK, " ", piece) if index in covered else piece for index, piece in enumerate(pieces)
        )
        self.structural = re.sub(self.COMMENT, self._blank, fenced, flags=re.DOTALL)
        self.masked = re.sub(self.INLINE_CODE, self._blank, self.structural)
        self.offsets = [0] + [found.end() for found in re.finditer("\n", self.masked)]
        self.structural_lines = [piece.removesuffix("\r") for piece in self.structural.split("\n")]
        self.heading_items = self._heading_items()
        self.link_items = self._link_items()
        self.anchor_set: Optional[Set[str]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _blank(self, found: re.Match[str]) -> str:
        """Replace a match by spaces, keeping its line breaks.

        Args:
            found (re.Match[str]): The match.

        Returns:
            str: The spaces, as long as the match.

        Notes:
            - Runs for every event: it is called for every comment and every code span of every page.
        """
        return re.sub(self.NOT_BREAK, " ", found.group(0))

    def _line_of(self, offset: int) -> int:
        """Give the line that holds an offset of the masked text.

        Args:
            offset (int): The offset.

        Returns:
            int: The line, from 1.
        """
        return bisect_right(self.offsets, offset)

    def _fences(self) -> List[Tuple[int, int, str]]:
        """Find the code fences of the raw lines.

        Returns:
            List[Tuple[int, int, str]]: The first line, the last line and the language of each fence, from 1. A fence
                never closed runs to the line after the last one.

        Notes:
            - Runs for every event: it reads every line of every page.
        """
        found: List[Tuple[int, int, str]] = []
        opened: Optional[Tuple[int, str, str]] = None
        for number, line in enumerate(self.lines, start=1):
            if opened is None:
                start = re.match(self.FENCE_OPEN, line)
                if start:
                    opened = (number, start.group(1), start.group(2))
                continue
            end = re.match(self.FENCE_CLOSE, line)
            if end and end.group(1)[0] == opened[1][0] and len(end.group(1)) >= len(opened[1]):
                found.append((opened[0], number, opened[2]))
                opened = None
        if opened is not None:
            found.append((opened[0], len(self.lines) + 1, opened[2]))
        return found

    def _heading_items(self) -> List[Tuple[int, int, str]]:
        """Find the headings outside code and comments.

        Returns:
            List[Tuple[int, int, str]]: The line, the level and the text of each heading.

        Notes:
            - Runs for every event: it reads every line of every page.
        """
        items: List[Tuple[int, int, str]] = []
        for number, line in enumerate(self.structural_lines, start=1):
            found = re.match(self.HEADING, line)
            if found:
                text = re.sub(self.HEADING_CLOSING, "", (found.group(2) or "").strip()).strip()
                items.append((number, len(found.group(1)), text))
        return items

    def _link_items(self) -> List[Tuple[int, str]]:
        """Find the targets of the links, images and reference definitions outside code.

        Returns:
            List[Tuple[int, str]]: The line and the target of each, in the order of the page.

        Notes:
            - Runs for every event: it reads the text of every page.
        """
        found: List[Tuple[int, int, str]] = []
        for match in re.finditer(self.INLINE_LINK, self.masked):
            target = match.group("angle") if match.group("angle") is not None else match.group("bare")
            found.append((match.start(), self._line_of(match.start()), target))
        for match in re.finditer(self.REFERENCE, self.masked, re.MULTILINE):
            target = match.group("angle") if match.group("angle") is not None else match.group("bare")
            found.append((match.start(), self._line_of(match.start()), target))
        return [(line, target) for _, line, target in sorted(found)]

    def _footer_index(self) -> Optional[Tuple[int, int]]:
        """Find the rule and the last line of a footer.

        Returns:
            Optional[Tuple[int, int]]: The index of the rule and the index of the last line, or ``None``.

        Notes:
            - Runs for every event: it reads the end of every page.
        """
        filled = [index for index, line in enumerate(self.lines) if line.strip()]
        if len(filled) < 2:
            return None
        rule, last = filled[-2], filled[-1]
        if self.lines[rule].strip() == SpecPageNavigation.RULE and self.ARROW in self.lines[last]:
            return rule, last
        return None

    def _ranges(self) -> List[Tuple[int, str, int, int]]:
        """Find the level-two sections.

        Returns:
            List[Tuple[int, str, int, int]]: The line of the heading, the heading as written and right-stripped, and
                the indexes of the first line of the body and of the line after it.

        Notes:
            - Runs for every event: it reads the headings of every page.
        """
        footer = self._footer_index()
        ranges: List[Tuple[int, str, int, int]] = []
        for position, (line, level, _) in enumerate(self.heading_items):
            if level != 2:
                continue
            end = len(self.lines)
            for next_line, next_level, _ in self.heading_items[position + 1 :]:
                if next_level <= 2:
                    end = next_line - 1
                    break
            if footer is not None and line <= footer[0] < end:
                end = footer[0]
            ranges.append((line, self.structural_lines[line - 1].rstrip(), line, end))
        return ranges

    def _anchor(self, text: str) -> str:
        """Give the anchor GitHub makes of a heading.

        Args:
            text (str): The text of the heading.

        Returns:
            str: The anchor, without its repetition number.

        Notes:
            - Runs for every event: it is called for every heading of every page.
        """
        label = re.sub(self.LINK_IN_TEXT, r"\1", text).lower()
        kept = "".join(char for char in label if char.isalnum() or char in "_ -")
        return kept.replace(" ", "-")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_readme(self) -> bool:
        """Tell whether the page is a folder README.

        Returns:
            bool: ``True`` when the file name is ``README.md``.
        """
        return self.path.name == self.README

    @property
    def title_line(self) -> int:
        """Give the line of the first level-one heading.

        Returns:
            int: The line, ``1`` when there is none.

        Notes:
            - Runs for every event: the checks log what they find about the title.
        """
        for line, level, _ in self.heading_items:
            if level == 1:
                return line
        return 1

    def title(self) -> Optional[str]:
        """Read the text of the first level-one heading.

        Returns:
            Optional[str]: The heading without its ``# ``, or ``None`` when the page has none.

        Notes:
            - Runs for every event: the checks log what they find about the title.
        """
        for _, level, text in self.heading_items:
            if level == 1:
                return text
        return None

    def headings(self) -> List[Tuple[int, int, str]]:
        """List the headings outside code.

        Returns:
            List[Tuple[int, int, str]]: The line, the level and the text of each heading.

        Notes:
            - Runs for every event: the checks log what they find about the headings.
        """
        return list(self.heading_items)

    def sections(self) -> List[Tuple[int, str, str]]:
        """List the level-two sections.

        Returns:
            List[Tuple[int, str, str]]: For each, the line of its heading, the heading as written and right-stripped,
                and its raw body up to the next heading of level one or two, or up to the footer.

        Notes:
            - Runs for every event: the checks log what they find about the sections.
        """
        return [(line, heading, "\n".join(self.lines[start:end])) for line, heading, start, end in self._ranges()]

    def links(self) -> List[Tuple[int, str]]:
        """List the targets of the links.

        Returns:
            List[Tuple[int, str]]: The line and the target as written of each inline link, image and reference
                definition outside code, footnotes left out.

        Notes:
            - Runs for every event: the checks log what they find about the links.
        """
        return list(self.link_items)

    def matches(self, pattern: str) -> List[Tuple[int, str]]:
        """Find a pattern in the text outside code and comments.

        Args:
            pattern (str): The regular expression, whose ``^`` and ``$`` match at each line.

        Returns:
            List[Tuple[int, str]]: The line and the whole text of each match.

        Notes:
            - Runs for every event: the checks log what they find.
        """
        return [
            (self._line_of(found.start()), found.group(0)) for found in re.finditer(pattern, self.masked, re.MULTILINE)
        ]

    def anchors(self) -> Set[str]:
        """List the anchors a link to this page can name.

        Returns:
            Set[str]: The GitHub anchor of each heading, repeated ones numbered, plus the ``id`` and ``name`` of the
                HTML anchors.

        Notes:
            - Runs for every event: the checks log what they find about the links.
        """
        if self.anchor_set is not None:
            return self.anchor_set
        seen: Dict[str, int] = {}
        found: Set[str] = set()
        for _, _, text in self.heading_items:
            anchor = self._anchor(text)
            count = seen.get(anchor, 0)
            seen[anchor] = count + 1
            found.add(anchor if count == 0 else f"{anchor}-{count}")
        for match in re.finditer(self.HTML_ANCHOR, self.structural):
            found.add(match.group(1))
        self.anchor_set = found
        return found

    def diagrams(self, heading: str) -> List[List[str]]:
        """Read the Mermaid diagrams of a section.

        Args:
            heading (str): The heading of the section as written, such as ``## Flowchart``.

        Returns:
            List[List[str]]: For each Mermaid block of that section, its stripped lines, without the blank ones and
                those that start with ``%%``.

        Notes:
            - Runs for every event: the checks log what they find about the diagrams.
        """
        diagrams: List[List[str]] = []
        for _, title, start, end in self._ranges():
            if title != heading.strip():
                continue
            for first, last, language in self.blocks:
                if language.lower() != self.MERMAID or not start < first <= end:
                    continue
                body = [line.strip() for line in self.lines[first : last - 1]]
                diagrams.append([line for line in body if line and not line.startswith(self.COMMENT_PREFIX)])
        return diagrams

    def breadcrumb(self) -> Optional[str]:
        """Read the breadcrumb.

        Returns:
            Optional[str]: The first non-blank line, when it comes before the title and holds the separator and a
                link, else ``None``.

        Notes:
            - Runs for every event: the navigation check logs what it finds.
        """
        for number, line in enumerate(self.lines, start=1):
            if not line.strip():
                continue
            linked = any(target_line == number for target_line, _ in self.link_items)
            if number < self.title_line and SpecPageNavigation.SEPARATOR in line and linked:
                return line
            return None
        return None

    def footer(self) -> Optional[str]:
        """Read the footer.

        Returns:
            Optional[str]: The last non-blank line, when the non-blank line before it is ``---`` and it holds the up
                arrow, else ``None``.

        Notes:
            - Runs for every event: the navigation check logs what it finds.
        """
        found = self._footer_index()
        return self.lines[found[1]] if found else None
