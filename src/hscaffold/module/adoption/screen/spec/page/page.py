from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class DrawnPage:
    """The text of a screen page drawn from an existing application: its statements, waiting marks and assembly.

    Attributes:
        MARK (ClassVar[str]): The mark of a statement no person has confirmed.
        SOURCE_PATTERN (ClassVar[str]): The pattern of the source of a statement, with its path and line.
        STATUS_ENTRY (ClassVar[str]): The entry of the document icon list that gives the icon of the status.
        STATUS_WORD (ClassVar[str]): The word of the status of a drawn page.
        PROPOSAL_SUFFIX (ClassVar[str]): The end of the name of the proposal of a page.
        STATES_HEADING (ClassVar[str]): The words of the heading of the States section.
        HEADING_PATTERN (ClassVar[str]): The pattern of a heading line.
        SEPARATOR_PATTERN (ClassVar[str]): The pattern of a table separator row.
        COMMENT_PATTERN (ClassVar[str]): The pattern of an HTML comment within one line.
        FENCES (ClassVar[Tuple[str, ...]]): The starts of a code fence line.
        STATE_HEADER (ClassVar[Tuple[str, ...]]): The header of a States table when the template has none.
        CELLS (ClassVar[Dict[str, str]]): The text of a States cell the inventory fills, by column header.
        UNKNOWN_CELL (ClassVar[str]): The text of a States cell the inventory says nothing about.
        icons (DocumentIcons): The document icon list.
        heading (DocumentHeading): The comparer of headings by their words.
        logger (Logger): The logger of the class.

    Notes:
        - This is the one place where the statement syntax of a drawn page is parsed.
        - The closing rule is the last ``---`` line followed by nothing, or only by the footer with its up link.
          Any other ``---`` line belongs to the body, so it cannot hide the statements after it.
        - **No page text is logged**, only counts.
    """

    MARK: ClassVar[str] = "(Proposed)"
    SOURCE_PATTERN: ClassVar[str] = r"Source: `(?P<path>[^`#]+)(?:#L(?P<line>[0-9]+))?`"
    STATUS_ENTRY: ClassVar[str] = "running"
    STATUS_WORD: ClassVar[str] = "drawn from the code"
    PROPOSAL_SUFFIX: ClassVar[str] = ".proposal.md"
    STATES_HEADING: ClassVar[str] = "## States"
    HEADING_PATTERN: ClassVar[str] = r"^ {0,3}#{1,6}(?:[ \t]|$)"
    SEPARATOR_PATTERN: ClassVar[str] = r"^\|?(?:[ \t]*:?-+:?[ \t]*\|)+(?:[ \t]*:?-+:?[ \t]*)?$"
    COMMENT_PATTERN: ClassVar[str] = r"<!--.*?-->"
    FENCES: ClassVar[Tuple[str, ...]] = ("```", "~~~")
    STATE_HEADER: ClassVar[Tuple[str, ...]] = ("State", "What it shows")
    CELLS: ClassVar[Dict[str, str]] = {"Images": "generated", "Source": "drawn"}
    UNKNOWN_CELL: ClassVar[str] = "None"

    def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of drawn pages.

        Args:
            icons (Optional[DocumentIcons]): The document icon list, the shipped one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.icons = icons if icons else DocumentIcons()
        self.heading = DocumentHeading()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _visible(self, lines: Sequence[str]) -> List[str]:
        """Blank the code fences and the HTML comments of lines, keeping their number.

        Args:
            lines (Sequence[str]): The lines of a text.

        Returns:
            List[str]: One line per line, stripped, empty inside a fence or a comment.
        """
        found: List[str] = []
        fence = ""
        commented = False
        for line in lines:
            text = line.strip()
            if fence:
                fence = "" if text.startswith(fence) else fence
                found.append("")
                continue
            if commented:
                commented = "-->" not in text
                text = "" if commented else text.split("-->", 1)[1].strip()
            fence = next((mark for mark in self.FENCES if text.startswith(mark)), "")
            if fence:
                found.append("")
                continue
            text = re.sub(self.COMMENT_PATTERN, "", text).strip()
            if text.startswith("<!--"):
                commented = True
                text = ""
            found.append(text)
        self.logger.debug("Read %d lines outside fences and comments.", len(found))
        return found

    def _bounds(self, lines: Sequence[str]) -> Tuple[int, int]:
        """Find where the body of a page starts and ends.

        Args:
            lines (Sequence[str]): The lines of the page.

        Returns:
            Tuple[int, int]: The index of the first section heading and the index after the last body line.
        """
        visible = self._visible(lines)
        end = len(lines)
        for index in range(len(lines) - 1, -1, -1):
            if visible[index] != SpecPageNavigation.RULE:
                continue
            tail = [line for line in lines[index + 1 :] if line.strip()]
            if not tail or (len(tail) == 1 and SpecPageNavigation.UP in tail[0]):
                end = index
                break
        prefix = SpecPageTemplate.SECTION_PREFIX
        start = next((index for index in range(end) if visible[index].startswith(prefix)), end)
        self.logger.debug("The body runs over %d lines.", end - start)
        return start, end

    def _cells(self, row: str) -> List[str]:
        """Split a table row into its stripped cells.

        Args:
            row (str): The row.

        Returns:
            List[str]: The cells, without the outer bars.
        """
        text = row.strip().removeprefix("|").removesuffix("|")
        cells = [cell.strip() for cell in text.split("|")]
        self.logger.debug("Split a row into %d cells.", len(cells))
        return cells

    def _state_header(self, template: str) -> List[str]:
        """Read the column headers of the States table of a template.

        Args:
            template (str): The template text.

        Returns:
            List[str]: The headers, ``STATE_HEADER`` when the section has no table of two columns or more.
        """
        lines = self._visible(template.splitlines())
        inside = False
        for index, line in enumerate(lines[:-1]):
            if line.startswith(SpecPageTemplate.SECTION_PREFIX):
                inside = self.heading.same(line, self.STATES_HEADING)
            elif inside and line.startswith("|") and re.match(self.SEPARATOR_PATTERN, lines[index + 1]):
                header = self._cells(line)
                if len(header) >= len(self.STATE_HEADER):
                    return header
        self.logger.debug("The template has no States table, using the default header.")
        return list(self.STATE_HEADER)

    def _state_table(
        self, template: str, screen: FoundScreen, source: str, screenshots: Sequence[ScreenshotEntry]
    ) -> List[str]:
        """Build the States table of a skeleton, one row per state of the screen.

        Args:
            template (str): The template text, whose table header is kept.
            screen (FoundScreen): The screen.
            source (str): The source of a state that has no screenshot.
            screenshots (Sequence[ScreenshotEntry]): The screenshots of the screen.

        Returns:
            List[str]: The header, the separator and the rows.
        """
        header = self._state_header(template)
        table = [f"| {' | '.join(header)} |", f"|{' --- |' * len(header)}"]
        for state in screen.states:
            shot = next((entry.path for entry in screenshots if entry.state == state), source)
            statement = self.statement_line(f"The route `{screen.route}` has the `{state}` state.", shot)
            rest = [self.CELLS.get(name, self.UNKNOWN_CELL) for name in header[2:]]
            table.append(f"| {' | '.join([state, statement, *rest])} |")
        self.logger.debug("Built a States table of %d rows.", len(screen.states))
        return table

    ############################
    # Publicly Exposed Methods #
    ############################

    def status_line(self) -> str:
        """Give the status line of a drawn page.

        Returns:
            str: The status prefix, the icon of a proposed status and ``STATUS_WORD``.
        """
        return f"{SpecPageTemplate.STATUS_PREFIX} {self.icons.badge(self.STATUS_ENTRY, self.STATUS_WORD)}"

    def body_of(self, text: str) -> str:
        """Give the body of a page.

        Args:
            text (str): The page text, or a body.

        Returns:
            str: The lines from the first section heading to the closing rule, empty when there is no section.
        """
        lines = text.splitlines()
        start, end = self._bounds(lines)
        self.logger.debug("Took the body of a page of %d lines.", len(lines))
        return "\n".join(lines[start:end])

    def statement_lines(self, text: str) -> List[Tuple[int, str]]:
        """List the statements of the body of a text.

        Args:
            text (str): The page text, or a body.

        Returns:
            List[Tuple[int, str]]: The line within ``text``, from 1, and the stripped line of each statement.
        """
        lines = text.splitlines()
        start, end = self._bounds(lines)
        visible = self._visible(lines)
        found: List[Tuple[int, str]] = []
        for index in range(start, end):
            line = visible[index]
            if not line or re.match(self.HEADING_PATTERN, line):
                continue
            if "|" in line and re.match(self.SEPARATOR_PATTERN, line):
                continue
            following = visible[index + 1] if index + 1 < end else ""
            if line.startswith("|") and "|" in following and re.match(self.SEPARATOR_PATTERN, following):
                continue
            found.append((index + 1, lines[index].strip()))
        self.logger.debug("Found %d statements.", len(found))
        return found

    def state_rows(self, text: str) -> List[Tuple[int, str]]:
        """List the data rows of the table of the States section.

        Args:
            text (str): The page text, or a body.

        Returns:
            List[Tuple[int, str]]: The line within ``text``, from 1, and the stripped first cell of each row.
        """
        visible = self._visible(text.splitlines())
        states: List[int] = []
        inside = False
        for number, line in enumerate(visible, start=1):
            if line.startswith(SpecPageTemplate.SECTION_PREFIX):
                inside = self.heading.same(line, self.STATES_HEADING)
            elif inside:
                states.append(number)
        rows = [
            (number, self._cells(line)[0])
            for number, line in self.statement_lines(text)
            if number in states and line.startswith("|")
        ]
        self.logger.debug("Found %d state rows.", len(rows))
        return rows

    def waiting_count(self, text: str) -> int:
        """Count the statements that still wait for a person.

        Args:
            text (str): The page text, or a body.

        Returns:
            int: The number of statements that hold ``MARK``.
        """
        count = sum(1 for _, line in self.statement_lines(text) if self.MARK in line)
        self.logger.debug("%d statements wait for confirmation.", count)
        return count

    def statement_line(self, statement: str, source: str) -> str:
        """Give a statement with its mark and its source.

        Args:
            statement (str): The statement.
            source (str): The path of a screenshot, or the path and line of a code file.

        Returns:
            str: The statement without its final full stop, the mark and the source.
        """
        text = statement.rstrip().removesuffix(".")
        self.logger.debug("Marked a statement.")
        return f"{text} {self.MARK}. Source: `{source}`"

    def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str:
        """Build the body of a page from the inventory only.

        Args:
            template (str): The text of the screen template.
            screen (FoundScreen): The screen.
            screenshots (Sequence[ScreenshotEntry]): The screenshots of the screen.

        Returns:
            str: Every section of the template in order, each with statements drawn from the inventory.

        Notes:
            - A screen with no file is sourced to its first screenshot. With neither, the source stays empty, so
              the check refuses the page rather than a source being made up.
        """
        source = f"{screen.file}#L{screen.line}" if screen.file else next((entry.path for entry in screenshots), "")
        route = screen.route
        parts: List[str] = []
        for position, section in enumerate(SpecPageTemplate(icons=self.icons).sections(template)):
            parts.extend([section, ""])
            if screen.states and self.heading.same(section, self.STATES_HEADING):
                parts.extend(self._state_table(template, screen, source, screenshots))
            elif position == 0:
                served = f"The `{screen.interface}` interface serves this screen at the route `{route}`."
                parts.append(self.statement_line(served, source))
            else:
                known = f"None: the inventory gives only the route `{route}` and its states."
                parts.append(self.statement_line(known, source))
            parts.append("")
        self.logger.info("Built the skeleton of a screen with %d states.", len(screen.states))
        return "\n".join(parts).rstrip()

    def assemble(self, created: str, body: str) -> str:
        """Put a drawn body into a page created from its template.

        Args:
            created (str): The text of the page as created.
            body (str): The drawn body.

        Returns:
            str: The page with the status of a drawn page and the body in place of the template sections.

        Notes:
            - Only the body of ``body`` is written, the part the check reads.
        """
        lines = created.splitlines()
        start, end = self._bounds(lines)
        head = [
            self.status_line() if line.startswith(SpecPageTemplate.STATUS_PREFIX) else line for line in lines[:start]
        ]
        parts = [*head, *self.body_of(body).strip().splitlines(), "", *lines[end:]]
        self.logger.debug("Assembled a page of %d lines.", len(parts))
        return "\n".join(parts).rstrip() + "\n"

    def proposal_of(self, page: Path, folder: Optional[Path] = None) -> Path:
        """Give the path of the proposal of a page.

        Args:
            page (Path): The page.
            folder (Optional[Path]): The folder of the proposals, the folder of the page when ``None``.

        Returns:
            Path: The proposal, named after the page.

        Notes:
            - **A proposal holds the ID of its page in its name**, so the drawing gives a folder outside the
              specifications: beside the page, the specification check would find the ID twice.
        """
        proposal = (folder if folder else page.parent) / f"{page.stem}{self.PROPOSAL_SUFFIX}"
        self.logger.debug("The proposal of %s is %s.", page.name, proposal.name)
        return proposal
