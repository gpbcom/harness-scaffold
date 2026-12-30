from __future__ import annotations

# Standard library imports
import re
import textwrap
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Match, Optional, Pattern, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.lesson import Lesson
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.lesson.exception import SERuleLessonPageUnreadableError


class LessonPageFile:
    """The lessons page, read and written by this class only (REQ-T07-12).

    Attributes:
        TEMPLATE (ClassVar[str]): The head of the page, relative to ``conf/templates/``.
        WIDTH_COLS (ClassVar[int]): The width the bullets are wrapped at.
        NO_FIX (ClassVar[str]): The fix written for a lesson that has none.
        NO_LESSON (ClassVar[str]): The line of the summary of a page with no lesson.
        STATUS_ICONS (ClassVar[Dict[LessonStatus, str]]): The name of the icon of each status in the icon list.
        STATUS_WORDS (ClassVar[Dict[LessonStatus, str]]): The word of each status.
        PARTS (ClassVar[Tuple[str, ...]]): The parts of a lesson, in page order.
        REQUIRED (ClassVar[Tuple[str, ...]]): The parts every lesson has.
        PROOF (ClassVar[Tuple[str, ...]]): The parts a closed lesson also has.
        HEADING_PATTERN (ClassVar[Pattern[str]]): Matches the heading of a lesson.
        NUMBER_PATTERN (ClassVar[Pattern[str]]): Matches the number of any lesson heading, in shape or not.
        ROW_PATTERN (ClassVar[Pattern[str]]): Matches a row of the summary, its number and its date.
        PART_PATTERN (ClassVar[Pattern[str]]): Matches the first line of a part.
        LIST_PATTERN (ClassVar[Pattern[str]]): Matches a list of names between backticks.
        ITEM_PATTERN (ClassVar[Pattern[str]]): Matches one name between backticks.
        icons (DocumentIcons): The icons of the page.
        text (TextFile): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No lesson text is ever logged**, only paths and counts.
        - The same lessons give the same bytes on every system.
    """

    TEMPLATE: ClassVar[str] = "rule/lesson-page.md"
    WIDTH_COLS: ClassVar[int] = 120
    NO_FIX: ClassVar[str] = "None yet."
    NO_LESSON: ClassVar[str] = "No lesson yet."
    STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {
        LessonStatus.OPEN: "not-started",
        LessonStatus.WORKED_AROUND: "warning",
        LessonStatus.CLOSED: "done",
        LessonStatus.BY_DESIGN: "information",
    }
    STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {
        LessonStatus.OPEN: "Open",
        LessonStatus.WORKED_AROUND: "Worked around",
        LessonStatus.CLOSED: "Closed",
        LessonStatus.BY_DESIGN: "By design",
    }
    PARTS: ClassVar[Tuple[str, ...]] = ("Status", "Seen", "What happened", "Cause", "Fix", "Test", "Rule")
    REQUIRED: ClassVar[Tuple[str, ...]] = ("Status", "Seen", "What happened", "Cause", "Fix")
    PROOF: ClassVar[Tuple[str, ...]] = ("Test", "Rule")
    HEADING_PATTERN: ClassVar[Pattern[str]] = re.compile(r'### <a id="([^"]*)"></a>\S+ L-(\d+): (.*)')
    NUMBER_PATTERN: ClassVar[Pattern[str]] = re.compile(r"^###\s.*?\bL-(\d+):", re.MULTILINE)
    ROW_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\| \[L-(\d+)\]\([^)]*\) \| ([^|]*) \|[^|]*\|[^|]*\|")
    PART_PATTERN: ClassVar[Pattern[str]] = re.compile(r"- \*\*([^*]+):\*\*(.*)")
    LIST_PATTERN: ClassVar[Pattern[str]] = re.compile(r"`[^`]+`(, `[^`]+`)*")
    ITEM_PATTERN: ClassVar[Pattern[str]] = re.compile(r"`([^`]+)`")

    def __init__(
        self,
        icons: Optional[DocumentIcons] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader and writer of the lessons page.

        Args:
            icons (Optional[DocumentIcons]): The icons, the shipped list when ``None``.
            text (Optional[TextFile]): The reader and writer of files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.icons = icons if icons else DocumentIcons()
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ident(self, number: int) -> str:
        """Write the ID of a lesson number, as ``Lesson.ident`` does.

        Args:
            number (int): The number, which may be one the model refuses.

        Returns:
            str: ``L-`` followed by the number on two digits at least.
        """
        return f"L-{number:02d}"

    def _head(self) -> str:
        """Read the template of the head of the page and fill its icons.

        Returns:
            str: The head, with no new line at its end.
        """
        path = AppConfigFile().templates().joinpath(*self.TEMPLATE.split("/"))
        self.logger.debug("Reading the template %s.", path)
        return self.icons.fill(self.text.read(path)).rstrip("\n")

    def _bullet(self, part: str, value: str) -> str:
        """Write one part of a lesson as a wrapped bullet.

        Args:
            part (str): The name of the part.
            value (str): The text of the part.

        Returns:
            str: The lines of the bullet.
        """
        return textwrap.fill(
            " ".join(f"- **{part}:** {value}".split()),
            width=self.WIDTH_COLS,
            subsequent_indent="  ",
            break_long_words=False,
            break_on_hyphens=False,
        )

    def _section(self, lesson: Lesson) -> List[str]:
        """Write the section of one lesson.

        Args:
            lesson (Lesson): The lesson.

        Returns:
            List[str]: The lines of the section, a blank line first.
        """
        icon = self.icons.icon(self.STATUS_ICONS[lesson.status])
        lines = [
            "",
            f'### <a id="{lesson.ident.lower()}"></a>{icon} {lesson.ident}: {lesson.title}',
            "",
            self._bullet("Status", self.status_label(lesson.status)),
            self._bullet("Seen", lesson.seen),
            self._bullet("What happened", lesson.what),
            self._bullet("Cause", lesson.cause),
            self._bullet("Fix", lesson.fix if lesson.fix else self.NO_FIX),
        ]
        for part, names in (("Test", lesson.tests), ("Rule", lesson.rules)):
            if names:
                lines.append(self._bullet(part, ", ".join(f"`{name}`" for name in names)))
        self.logger.debug("Wrote the section of one lesson in %d blocks.", len(lines))
        return lines

    def _finding(self, kind: FindingKind, file: str, subject: str, line: Optional[int] = None) -> RuleFinding:
        """Build one finding of the page.

        Args:
            kind (FindingKind): The kind of fault.
            file (str): The page.
            subject (str): What the finding names.
            line (Optional[int]): The line concerned, ``None`` when no line is.

        Returns:
            RuleFinding: The finding.
        """
        return RuleFinding(kind=kind, file=file, subject=subject, line=line)

    def _blocks(
        self, lines: List[str], start: int, file: str
    ) -> Tuple[List[Tuple[int, Match[str], List[Tuple[int, str]]]], List[RuleFinding]]:
        """Group the lines of the lessons section under their headings.

        Args:
            lines (List[str]): The lines of the page.
            start (int): The index of the first line after the heading of the section.
            file (str): The page.

        Returns:
            Tuple[List[Tuple[int, Match[str], List[Tuple[int, str]]]], List[RuleFinding]]: For each lesson its line
                number, its heading and its numbered lines, then the findings of the lines under no lesson.
        """
        blocks: List[Tuple[int, Match[str], List[Tuple[int, str]]]] = []
        findings: List[RuleFinding] = []
        inside = False
        for number, line in enumerate(lines[start:], start=start + 1):
            heading = self.HEADING_PATTERN.fullmatch(line)
            if heading:
                blocks.append((number, heading, []))
                inside = True
            elif line.startswith("#"):
                findings.append(self._finding(FindingKind.LESSON_PAGE_UNREADABLE, file, "heading", number))
                inside = False
            elif inside:
                blocks[-1][2].append((number, line))
            elif line:
                findings.append(self._finding(FindingKind.LESSON_PAGE_UNREADABLE, file, "stray line", number))
        self.logger.debug("Found %d lesson sections.", len(blocks))
        return blocks, findings

    def _parts(self, ident: str, body: List[Tuple[int, str]], file: str) -> Tuple[Dict[str, str], List[RuleFinding]]:
        """Read the parts of one lesson, their wrapped lines joined.

        Args:
            ident (str): The ID of the lesson.
            body (List[Tuple[int, str]]): The numbered lines under its heading.
            file (str): The page.

        Returns:
            Tuple[Dict[str, str], List[RuleFinding]]: The text of each part, then the findings of the lines.
        """
        pieces: Dict[str, List[str]] = {}
        findings: List[RuleFinding] = []
        current: Optional[str] = None
        for number, line in body:
            first = self.PART_PATTERN.fullmatch(line)
            fault = ""
            if first:
                current = first.group(1)
                if current not in self.PARTS or current in pieces:
                    fault = f"{ident}: {current}"
                    current = None
                else:
                    pieces[current] = [first.group(2).strip()]
            elif line.startswith("  ") and current is not None:
                pieces[current].append(line.strip())
            elif line:
                fault = f"{ident}: stray line"
            else:
                current = None
            if fault:
                findings.append(self._finding(FindingKind.LESSON_PAGE_UNREADABLE, file, fault, number))
        self.logger.debug("Read %d parts of one lesson.", len(pieces))
        return {part: " ".join(piece for piece in texts if piece) for part, texts in pieces.items()}, findings

    def _lesson(
        self, number: int, title: str, date: str, status: LessonStatus, parts: Dict[str, str]
    ) -> Optional[Lesson]:
        """Build the lesson of one section.

        Args:
            number (int): The number of the lesson.
            title (str): The title of its heading.
            date (str): The date of its summary row.
            status (LessonStatus): The status of its label.
            parts (Dict[str, str]): The text of each part, every required one included.

        Returns:
            Optional[Lesson]: The lesson, ``None`` when a list is out of shape or the model refuses a value.
        """
        names: Dict[str, List[str]] = {}
        for part in self.PROOF:
            value = parts.get(part)
            if value is not None and not self.LIST_PATTERN.fullmatch(value):
                self.logger.debug("A list of names is out of shape.")
                return None
            names[part] = self.ITEM_PATTERN.findall(value or "")
        try:
            return Lesson(
                number=number,
                title=title,
                date=date,
                status=status,
                seen=parts["Seen"],
                what=parts["What happened"],
                cause=parts["Cause"],
                fix="" if parts["Fix"] == self.NO_FIX else parts["Fix"],
                tests=names["Test"],
                rules=names["Rule"],
            )
        except (ValidationError, SEInvalidModelException) as error:
            self.logger.debug("The model refuses a lesson: %s.", type(error).__name__)
            return None

    def _scan(self, text: str, file: str) -> Tuple[List[Lesson], List[RuleFinding]]:
        """Read the lessons of a page and every fault of its shape.

        Args:
            text (str): The page.
            file (str): The name of the page, for the findings.

        Returns:
            Tuple[List[Lesson], List[RuleFinding]]: The readable lessons, in section order, then the findings.
        """
        lines = self.text.normalise(text).split("\n")
        heading = self.icons.heading(2, "contents", "Lessons")
        if heading not in lines:
            self.logger.debug("The page has no lessons section.")
            return [], [self._finding(FindingKind.LESSON_PAGE_UNREADABLE, file, "lessons section")]
        start = lines.index(heading)
        rows: Dict[int, str] = {}
        for line in lines[:start]:
            row = self.ROW_PATTERN.fullmatch(line)
            if row:
                rows[int(row.group(1))] = row.group(2).strip()
        labels = {self.status_label(status): status for status in LessonStatus}
        blocks, findings = self._blocks(lines, start + 1, file)
        lessons: List[Lesson] = []
        seen: List[int] = []
        repeated: List[int] = []
        for line_number, match, body in blocks:
            number = int(match.group(2))
            ident = self._ident(number)
            if number in seen and number not in repeated:
                repeated.append(number)
                findings.append(self._finding(FindingKind.LESSON_ID_REPEATED, file, ident, line_number))
            seen.append(number)
            parts, faults = self._parts(ident, body, file)
            findings.extend(faults)
            status = labels.get(parts.get("Status", ""))
            required = self.REQUIRED + (self.PROOF if status == LessonStatus.CLOSED else ())
            missing = [part for part in required if part not in parts]
            findings.extend(
                self._finding(FindingKind.LESSON_PART_MISSING, file, f"{ident}: {part}", line_number)
                for part in missing
            )
            wrong: List[str] = []
            if match.group(1) != ident.lower():
                wrong.append("anchor")
            if number not in rows:
                wrong.append("summary row")
            if "Status" in parts and status is None:
                wrong.append("status")
            if status is not None and number in rows and not [part for part in missing if part in self.REQUIRED]:
                lesson = self._lesson(number, match.group(3), rows[number], status, parts)
                if lesson:
                    lessons.append(lesson)
                else:
                    wrong.append("value")
            findings.extend(
                self._finding(FindingKind.LESSON_PAGE_UNREADABLE, file, f"{ident}: {fault}", line_number)
                for fault in wrong
            )
        findings.extend(
            self._finding(FindingKind.LESSON_PAGE_UNREADABLE, file, f"{self._ident(number)}: section")
            for number in rows
            if number not in seen
        )
        self.logger.debug("Scanned %d lessons with %d findings.", len(lessons), len(findings))
        return lessons, findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def status_label(self, status: LessonStatus) -> str:
        """Give the label of a status.

        Args:
            status (LessonStatus): The status.

        Returns:
            str: The icon of the status, a space and its word.
        """
        return f"{self.icons.icon(self.STATUS_ICONS[status])} {self.STATUS_WORDS[status]}"

    def render(self, lessons: List[Lesson]) -> str:
        """Write the page of some lessons.

        Args:
            lessons (List[Lesson]): The lessons, in any order.

        Returns:
            str: The page, ending with one new line.
        """
        ordered = sorted(lessons, key=lambda lesson: lesson.number)
        lines = [self._head(), "", self.icons.heading(2, "summary", "Summary"), ""]
        if ordered:
            lines += ["| ID | Date | Problem | Status |", "| --- | --- | --- | --- |"]
            lines += [
                f"| [{lesson.ident}](#{lesson.ident.lower()}) | {lesson.date} | {lesson.title} "
                f"| {self.status_label(lesson.status)} |"
                for lesson in ordered
            ]
        else:
            lines.append(self.NO_LESSON)
        lines += ["", self.icons.heading(2, "contents", "Lessons")]
        for lesson in ordered:
            lines += self._section(lesson)
        self.logger.debug("Wrote a page of %d lessons.", len(ordered))
        return "\n".join(lines) + "\n"

    def numbers(self, text: str) -> List[int]:
        """Give the number of every lesson heading of a page, in its shape or not.

        Args:
            text (str): The page.

        Returns:
            List[int]: The numbers, in page order.
        """
        return [int(number) for number in self.NUMBER_PATTERN.findall(self.text.normalise(text))]

    def findings(self, text: str, file: str) -> List[RuleFinding]:
        """Give every fault of the shape of a page.

        Args:
            text (str): The page.
            file (str): The name of the page, for the findings.

        Returns:
            List[RuleFinding]: The findings, empty when the page is in its shape.
        """
        return self._scan(text, file)[1]

    def parse(self, text: str) -> List[Lesson]:
        """Read the lessons of a page.

        Args:
            text (str): The page.

        Returns:
            List[Lesson]: The lessons, in section order.

        Raises:
            SERuleLessonPageUnreadableError: If the page is not in its shape.
        """
        lessons, findings = self._scan(text, "lessons page")
        if findings:
            first = findings[0]
            where = f" at line {first.line}" if first.line else ""
            self.logger.error("The lessons page has %d findings.", len(findings))
            raise SERuleLessonPageUnreadableError(
                f"The lessons page is unreadable{where}: {first.kind.value}, {first.subject}.",
                "Restore the page as its command wrote it, then run the command again.",
            )
        self.logger.info("Read %d lessons.", len(lessons))
        return lessons

    def read(self, path: Path) -> List[Lesson]:
        """Read the lessons of the page of a project.

        Args:
            path (Path): The page.

        Returns:
            List[Lesson]: The lessons, none when the path is no file.
        """
        if not path.is_file():
            self.logger.debug("There is no lessons page at %s.", path)
            return []
        return self.parse(self.text.read(path))

    def write(self, path: Path, lessons: List[Lesson]) -> None:
        """Write the page of some lessons, creating its parent folders.

        Args:
            path (Path): The page.
            lessons (List[Lesson]): The lessons.
        """
        self.text.write(path, self.render(lessons))
        self.logger.info("Wrote %d lessons to %s.", len(lessons), path)
