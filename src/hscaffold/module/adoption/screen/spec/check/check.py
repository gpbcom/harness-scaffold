from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.adoption.screen.draft.enums import DraftCause
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding
from hscaffold.module.adoption.screen.spec.page.page import DrawnPage
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class DraftCheck:
    """Check a drawn screen specification before it is written: its sections, marks, sources and states.

    Attributes:
        NUMBER_SEPARATOR (ClassVar[str]): The character that carries a line number through the section parser.
        PARENT_SEGMENT (ClassVar[str]): The path segment that goes up a folder.
        root (Path): The project root every source is read below.
        page (DrawnPage): The parser of the statements and the States rows.
        template (SpecPageTemplate): The parser of the sections.
        logger (Logger): The logger of the class.

    Notes:
        - This is the check of the engine, not of the agent that drew the draft.
        - **It only reads files and never writes.**
        - **No page text is logged**, only lines, causes and counts.
    """

    NUMBER_SEPARATOR: ClassVar[str] = "\t"
    PARENT_SEGMENT: ClassVar[str] = ".."

    def __init__(
        self,
        root: Path,
        page: Optional[DrawnPage] = None,
        template: Optional[SpecPageTemplate] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check of the drafts of one project.

        Args:
            root (Path): The project root.
            page (Optional[DrawnPage]): The parser of drawn pages, a new one when ``None``.
            template (Optional[SpecPageTemplate]): The parser of the sections, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.page = page if page else DrawnPage()
        self.template = template if template else SpecPageTemplate()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _finding(self, line: int, statement: str, cause: DraftCause) -> DraftFinding:
        """Refuse one statement of a draft.

        Args:
            line (int): The line of the statement in the body.
            statement (str): The statement.
            cause (DraftCause): Why it is refused.

        Returns:
            DraftFinding: The finding.
        """
        self.logger.warning("Refused line %d of a draft: %s.", line, cause.value)
        return DraftFinding(line=line, statement=statement, cause=cause)

    def _numbered_sections(self, body: str) -> List[Tuple[int, str]]:
        """List the sections of a body with their lines.

        Args:
            body (str): The body.

        Returns:
            List[Tuple[int, str]]: The line, from 1, and the heading of each section.

        Notes:
            - Each line carries its number behind it, so the one section parser gives the lines too.
        """
        numbered = "\n".join(
            f"{line}{self.NUMBER_SEPARATOR}{number}" for number, line in enumerate(body.splitlines(), start=1)
        )
        found: List[Tuple[int, str]] = []
        for section in self.template.sections(numbered):
            heading, number = section.rsplit(self.NUMBER_SEPARATOR, 1)
            found.append((int(number), heading.rstrip()))
        self.logger.debug("Located %d sections.", len(found))
        return found

    def _line_count(self, path: Path) -> int:
        """Count the lines of a source file.

        Args:
            path (Path): The file.

        Returns:
            int: The number of lines, 0 when the file cannot be read as UTF-8.
        """
        try:
            with path.open(encoding="utf-8") as handle:
                count = sum(1 for _ in handle)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("A source cannot be read: %s", type(error).__name__)
            return 0
        self.logger.debug("A source has %d lines.", count)
        return count

    def _exists(self, source: str, line: Optional[str]) -> bool:
        """Tell whether a source is a file below the root that has the cited line.

        Args:
            source (str): The root-relative path, with forward slashes.
            line (Optional[str]): The digits of the cited line, ``None`` when the source cites no line.

        Returns:
            bool: ``False`` for a path that is absolute, holds a backslash or a parent segment, leaves the root or is
                no file, and for a line outside the file.
        """
        pure = PurePosixPath(source)
        if pure.is_absolute() or "\\" in source or self.PARENT_SEGMENT in pure.parts:
            self.logger.debug("A source is not a root-relative path.")
            return False
        try:
            root = self.root.resolve()
            path = (root / pure).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                self.logger.debug("A source is no file below the root.")
                return False
            number = None if line is None else int(line)
        except (OSError, ValueError) as error:
            self.logger.warning("A source cannot be resolved: %s", type(error).__name__)
            return False
        self.logger.debug("A source is a file below the root.")
        return number is None or 1 <= number <= self._line_count(path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def section_problems(self, body: str, template: str) -> List[DraftFinding]:
        """List the sections that are missing, out of order, blank or extra.

        Args:
            body (str): The body of the draft.
            template (str): The text of the screen template.

        Returns:
            List[DraftFinding]: One finding per refused section, at its line, or at line 1 when it is missing.

        Notes:
            - A section is blank when it holds no statement, so one of only comments, fences or subheadings is blank.
            - A section given twice is extra the second time.
        """
        words = self.page.heading.words
        expected = self.template.sections(template)
        positions = {words(heading): index for index, heading in enumerate(expected)}
        sections = self._numbered_sections(body)
        statements = [number for number, _ in self.page.statement_lines(body)]
        ends = [number for number, _ in sections[1:]] + [len(body.splitlines()) + 1]
        seen: List[str] = []
        highest = 0
        findings: List[DraftFinding] = []
        for (start, heading), end in zip(sections, ends, strict=False):
            name = words(heading)
            position = positions.get(name)
            if position is None or name in seen:
                findings.append(self._finding(start, heading, DraftCause.SECTION))
                continue
            seen.append(name)
            if position < highest or not any(start < number < end for number in statements):
                findings.append(self._finding(start, heading, DraftCause.SECTION))
            highest = max(highest, position)
        findings.extend(
            self._finding(1, heading, DraftCause.SECTION) for heading in expected if words(heading) not in seen
        )
        self.logger.debug("Found %d section problems.", len(findings))
        return findings

    def source_problems(self, body: str) -> List[DraftFinding]:
        """List the statements with no mark, no source or a source that does not exist.

        Args:
            body (str): The body of the draft.

        Returns:
            List[DraftFinding]: The findings, in line order.
        """
        findings: List[DraftFinding] = []
        for number, statement in self.page.statement_lines(body):
            if self.page.MARK not in statement:
                findings.append(self._finding(number, statement, DraftCause.NO_MARK))
            sources = list(re.finditer(self.page.SOURCE_PATTERN, statement))
            if not sources:
                findings.append(self._finding(number, statement, DraftCause.NO_SOURCE))
            elif not all(self._exists(found["path"], found["line"]) for found in sources):
                findings.append(self._finding(number, statement, DraftCause.MISSING_SOURCE))
        self.logger.debug("Found %d source problems.", len(findings))
        return findings

    def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]:
        """List the States rows that name a state the screen was not found in.

        Args:
            body (str): The body of the draft.
            states (Sequence[str]): The states of the screen.

        Returns:
            List[DraftFinding]: One finding per unknown state.
        """
        lines = body.splitlines()
        findings = [
            self._finding(number, lines[number - 1].strip(), DraftCause.UNKNOWN_STATE)
            for number, state in self.page.state_rows(body)
            if state not in states
        ]
        self.logger.debug("Found %d state problems.", len(findings))
        return findings

    def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]:
        """List everything that keeps a draft from being written.

        Args:
            body (str): The body of the draft.
            template (str): The text of the screen template.
            states (Sequence[str]): The states of the screen.

        Returns:
            List[DraftFinding]: The findings sorted by line then cause, empty when the draft may be written.
        """
        findings = [
            *self.section_problems(body, template),
            *self.source_problems(body),
            *self.state_problems(body, states),
        ]
        self.logger.info("Checked a draft: %d findings.", len(findings))
        return sorted(findings, key=lambda finding: (finding.line, finding.cause.value))
