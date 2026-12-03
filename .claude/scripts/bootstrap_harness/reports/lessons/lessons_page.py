from __future__ import annotations

# Standard library imports
import re
import textwrap
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.reports.lessons.models.enums import LessonStatus
from bootstrap_harness.reports.lessons.models.exceptions import SELessonsPageUnreadable
from bootstrap_harness.reports.lessons.models.lesson import Lesson


class LessonsPage:
    """Reads and writes ``docs/tickets/LESSONS.md``, the harness's lessons, in the one shape it allows (TKT-22).

    Attributes:
        INTRO (str): The text above the summary, the same on every page.
        STATUS_LABELS (Dict[LessonStatus, str]): The label of each status, in the summary and in each lesson.
        RULE_LINK (str): The link to a rule of the index, with ``{rule}`` and ``{anchor}``.
        NO_FIX (str): What the Fix part says while there is none.
        WIDTH (int): The longest line the page holds.
        HEADING (re.Pattern[str]): A lesson's heading.
        FIELD (re.Pattern[str]): The first line of a part of a lesson.
        ROW (re.Pattern[str]): A row of the summary.
        logger (Logger): Logger instance.

    Notes:
        - **The page is the record, and ``lessons.py`` its only writer**: ``parse`` reads it into ``Lesson`` values,
          ``render`` writes them back. A page is in its shape when ``render(parse(text)) == text``, which
          ``lessons.py check`` verifies, so a hand edit that breaks the shape fails CI, and ``lessons.py format``
          puts it back.
        - Each part of a lesson is one bullet, wrapped at ``WIDTH`` without breaking a word or a link, so that the
          text of a part reads back as it was written, its white space made single.
    """

    INTRO: ClassVar[str] = (
        "# 🧠 Harness lessons\n"
        "\n"
        "Every problem the ticket harness has caused or let through, while planning or running the tickets of the\n"
        "roadmap. The rules are in [`.claude/rules/tickets.md`](../../.claude/rules/tickets.md); this page keeps what\n"
        "happened, so that each problem is closed once and never met twice\n"
        "([TKT-22](../../.claude/rules/tickets.md#tkt-22)).\n"
        "\n"
        "## How this page works\n"
        "\n"
        "- **`lessons.py` writes this page, and nothing else does**: `python3 .claude/scripts/reports/lessons.py add`\n"
        "  records a lesson the day it is met, `update` changes it, and `check` (run by CI) refuses a page in another\n"
        "  shape, or a lesson the harness cites that is not here.\n"
        "- One lesson per problem, with an ID (`L-<nn>`) that never changes and is never reused. The lessons the\n"
        "  harness cites from the project it was copied from keep the IDs they had there, so the IDs have gaps.\n"
        "- Each lesson has the same parts: **Status**, **Seen**, **What happened**, **Cause**, **Fix**, then\n"
        "  **Test** and **Rule** once it is fixed.\n"
        "- A lesson is closed (🟢) only with the three things the harness asks of every gap: the fix, a test that\n"
        "  fails without it, and the rule that lists that test among its enforcers in\n"
        "  [`.claude/rules/enforcement.json`](../../.claude/rules/enforcement.json) (TKT-22).\n"
        "\n"
        "| Status | Means |\n"
        "| --- | --- |\n"
        "| 🔴 Open | Not fixed. The next run can meet it again |\n"
        "| 🟡 Worked around | Handled by hand or by a habit of the session, with no test or rule behind it |\n"
        "| 🟢 Closed | Fixed, tested and ruled |\n"
        '| ⚪ By design | Expected behaviour, recorded so nobody "fixes" it |\n'
    )
    STATUS_LABELS: ClassVar[Dict[LessonStatus, str]] = {
        LessonStatus.OPEN: "🔴 Open",
        LessonStatus.WORKED_AROUND: "🟡 Worked around",
        LessonStatus.CLOSED: "🟢 Closed",
        LessonStatus.BY_DESIGN: "⚪ By design",
    }
    RULE_LINK: ClassVar[str] = "[{rule}](../../.claude/rules/tickets.md#{anchor})"
    NO_FIX: ClassVar[str] = "None yet."
    WIDTH: ClassVar[int] = 120
    HEADING: ClassVar[re.Pattern[str]] = re.compile(r'^### <a id="l-(\d+)"></a>L-(\d+): (.+)$')
    FIELD: ClassVar[re.Pattern[str]] = re.compile(r"^- \*\*([A-Za-z ]+):\*\* (.*)$")
    ROW: ClassVar[re.Pattern[str]] = re.compile(r"^\| \[L-(\d+)\]\(#l-\d+\) \| (\d{4}-\d{2}-\d{2}) \| ")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the page reader and writer.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _bullet(self, name: str, text: str) -> str:
        """Write one part of a lesson as a bullet wrapped at ``WIDTH``.

        Args:
            name (str): The part's name.
            text (str): Its text.

        Returns:
            str: The bullet, its lines after the first indented by two spaces.
        """
        return textwrap.fill(
            f"- **{name}:** {' '.join(text.split())}",
            width=self.WIDTH,
            subsequent_indent="  ",
            break_long_words=False,
            break_on_hyphens=False,
        )

    def _status(self, label: str, number: int) -> LessonStatus:
        """Read a status from its label.

        Args:
            label (str): The label, such as ``🟢 Closed``.
            number (int): The lesson's number, for the message.

        Returns:
            LessonStatus: The status.

        Raises:
            SELessonsPageUnreadable: When the label names no status.
        """
        for status, known in self.STATUS_LABELS.items():
            if label.strip() == known:
                return status
        self.logger.error("L-%02d has an unknown status.", number)
        raise SELessonsPageUnreadable(
            f"L-{number:02d}: unknown status {label.strip()!r}. "  # noqa: E501
            f"Use one of {', '.join(self.STATUS_LABELS.values())}."
        )

    def _parts(self, lines: List[str], number: int) -> Dict[str, str]:
        """Read the parts of one lesson, each bullet with its continuation lines.

        Args:
            lines (List[str]): The lines below the lesson's heading.
            number (int): The lesson's number, for the messages.

        Returns:
            Dict[str, str]: The text of each part, by name, its lines joined by single spaces.

        Raises:
            SELessonsPageUnreadable: When a line belongs to no part, or a part appears twice.
        """
        parts: Dict[str, str] = {}
        name = ""
        for line in lines:
            match = self.FIELD.match(line)
            if match:
                name = match.group(1)
                if name in parts:
                    self.logger.error("L-%02d repeats a part.", number)
                    raise SELessonsPageUnreadable(f"L-{number:02d}: the part {name!r} appears twice.")
                parts[name] = match.group(2)
            elif line.startswith("  ") and name:
                parts[name] += " " + line.strip()
            elif line.strip():
                self.logger.error("L-%02d holds a line outside its parts.", number)
                raise SELessonsPageUnreadable(f"L-{number:02d}: a line belongs to no part: {line.strip()[:60]!r}.")
        return parts

    def _lesson(self, number: int, title: str, date: str, lines: List[str]) -> Lesson:
        """Build one lesson from its heading, its summary date and the lines below its heading.

        Args:
            number (int): The lesson's number.
            title (str): Its title.
            date (str): The day the summary gives it, empty when the summary has no row for it.
            lines (List[str]): The lines below its heading.

        Returns:
            Lesson: The lesson.

        Raises:
            SELessonsPageUnreadable: When a part is unknown or missing, or the status is unknown.
        """
        parts = self._parts(lines, number)
        known = {"Status", "Seen", "What happened", "Cause", "Fix", "Test", "Rule"}
        unknown = sorted(set(parts) - known)
        missing = [name for name in ("Status", "Seen", "What happened", "Cause", "Fix") if name not in parts]
        if unknown or missing:
            self.logger.error("L-%02d has unknown or missing parts.", number)
            raise SELessonsPageUnreadable(
                f"L-{number:02d}: parts unknown {unknown}, missing {missing}. "  # noqa: E501
                f"Each lesson has Status, Seen, What happened, Cause, Fix, and Test and Rule once fixed."
            )
        fix = parts["Fix"]
        return Lesson(
            number=number,
            title=title,
            date=date,
            status=self._status(parts["Status"], number),
            seen=parts["Seen"],
            what=parts["What happened"],
            cause=parts["Cause"],
            fix="" if fix == self.NO_FIX else fix,
            tests=tuple(re.findall(r"`([^`]+)`", parts.get("Test", ""))),
            rules=tuple(dict.fromkeys(re.findall(r"\bTKT-\d+\b", parts.get("Rule", "")))),
        )

    def _section(self, lesson: Lesson) -> List[str]:
        """Write the section of one lesson.

        Args:
            lesson (Lesson): The lesson.

        Returns:
            List[str]: Its lines: the heading, a blank line and one bullet per part.
        """
        self.logger.debug("Writing the section of the lesson %s.", lesson.ident)
        bullets = [
            self._bullet("Status", self.STATUS_LABELS[lesson.status]),
            self._bullet("Seen", lesson.seen),
            self._bullet("What happened", lesson.what),
            self._bullet("Cause", lesson.cause),
            self._bullet("Fix", lesson.fix or self.NO_FIX),
        ]
        if lesson.tests:
            bullets.append(self._bullet("Test", ", ".join(f"`{test}`" for test in lesson.tests)))
        if lesson.rules:
            links = [self.RULE_LINK.format(rule=rule, anchor=rule.lower()) for rule in lesson.rules]
            bullets.append(self._bullet("Rule", ", ".join(links)))
        return [f'### <a id="l-{lesson.number:02d}"></a>{lesson.ident}: {lesson.title}', "", *bullets]

    ############################
    # Publicly Exposed Methods #
    ############################

    def parse(self, text: str) -> List[Lesson]:
        """Read the lessons of a page.

        Args:
            text (str): The page.

        Returns:
            List[Lesson]: The lessons, in the order of their sections.

        Raises:
            SELessonsPageUnreadable: When a heading's anchor and ID differ, an ID appears twice, or a lesson is not
                in its shape.
        """
        lines = text.splitlines()
        dates: Dict[int, str] = {}
        for line in lines:
            row = self.ROW.match(line)
            if row:
                dates[int(row.group(1))] = row.group(2)
        sections: List[Tuple[int, str, List[str]]] = []
        for line in lines:
            heading = self.HEADING.match(line)
            if heading:
                if heading.group(1) != heading.group(2):
                    self.logger.error("A lesson's anchor and ID differ.")
                    raise SELessonsPageUnreadable(f"L-{heading.group(2)}: its anchor says l-{heading.group(1)}.")
                sections.append((int(heading.group(2)), heading.group(3).strip(), []))
            elif sections:
                sections[-1][2].append(line)
        numbers = [number for number, _, _ in sections]
        twice = sorted({number for number in numbers if numbers.count(number) > 1})
        if twice:
            self.logger.error("Some lesson IDs appear twice.")
            raise SELessonsPageUnreadable(
                f"These lesson IDs appear twice: {', '.join(f'L-{number:02d}' for number in twice)}. "  # noqa: E501
                f"An ID is never reused."
            )
        lessons = [self._lesson(number, title, dates.get(number, ""), body) for number, title, body in sections]
        self.logger.debug("Read %d lessons.", len(lessons))
        return lessons

    def render(self, lessons: List[Lesson]) -> str:
        """Write a page from its lessons.

        Args:
            lessons (List[Lesson]): The lessons, in any order.

        Returns:
            str: The page: the introduction, the summary and one section per lesson, by number.
        """
        ordered = sorted(lessons, key=lambda lesson: lesson.number)
        lines = [self.INTRO.rstrip("\n"), "", '## <a id="summary"></a>📑 Summary', ""]
        if ordered:
            lines += ["| ID | Date | Problem | Status |", "| --- | --- | --- | --- |"]
            for lesson in ordered:
                lines.append(
                    f"| [{lesson.ident}](#l-{lesson.number:02d}) | {lesson.date} | {lesson.title} "
                    f"| {self.STATUS_LABELS[lesson.status]} |"
                )
        else:
            lines.append("No lesson yet.")
        lines += ["", '## <a id="lessons"></a>📋 Lessons']
        for lesson in ordered:
            lines += ["", *self._section(lesson)]
        self.logger.debug("Wrote %d lessons.", len(ordered))
        return "\n".join(lines) + "\n"

    def read(self, path: Path) -> List[Lesson]:
        """Read the lessons of the page at a path.

        Args:
            path (Path): The page.

        Returns:
            List[Lesson]: Its lessons, none when the page does not exist.

        Raises:
            SELessonsPageUnreadable: When the page is not in its shape.
        """
        if not path.is_file():
            self.logger.debug("No lessons page at %s.", path)
            return []
        return self.parse(path.read_text(encoding="utf-8"))

    def write(self, path: Path, lessons: List[Lesson]) -> None:
        """Write the page at a path from its lessons.

        Args:
            path (Path): The page.
            lessons (List[Lesson]): The lessons.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(lessons), encoding="utf-8")
        self.logger.info("Wrote %d lessons to %s.", len(lessons), path)
