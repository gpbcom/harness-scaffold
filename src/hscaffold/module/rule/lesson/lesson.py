from __future__ import annotations

# Standard library imports
import re
from datetime import date
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Union

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.lesson import Lesson
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.lesson.exception import SERuleLessonInputMissingError, SERuleLessonUnknownError
from hscaffold.module.rule.lesson.page.page import LessonPageFile
from hscaffold.module.rule.lesson.proof.proof import LessonProof


class LessonLog(RulesFlow):
    """The lessons of the project, added, updated and listed through the lessons page (REQ-T07-12).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        NONE (ClassVar[str]): The line printed when there is no lesson to list.
        ADDED (ClassVar[str]): The line printed for a recorded lesson.
        UPDATED (ClassVar[str]): The line printed for an updated lesson.
        REFUSED (ClassVar[str]): The line printed for a lesson closed without its proof.
        LINE (ClassVar[str]): The line of one listed lesson.
        ID_PATTERN (ClassVar[Pattern[str]]): Matches a lesson ID and captures its number.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        page (LessonPageFile): The only reader and writer of the lessons page.
        proof (LessonProof): What tells whether a closed lesson has its proof.
        today (Optional[date]): The day of a new lesson, the day of the call when ``None``.
        logger (Logger): The logger of the flow.

    Notes:
        - **No lesson text is ever logged**, only IDs and counts.
    """

    NONE: ClassVar[str] = "No lesson yet."
    ADDED: ClassVar[str] = "Recorded {ident}: {title}."
    UPDATED: ClassVar[str] = "Updated {ident}: {status}."
    REFUSED: ClassVar[str] = "{ident} stays {status}: it cannot be closed without its proof. Exit code 1."
    LINE: ClassVar[str] = "{ident}  {status}  {title}"
    ID_PATTERN: ClassVar[Pattern[str]] = re.compile(r"[Ll]-([0-9]+)")

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        page: Optional[LessonPageFile] = None,
        proof: Optional[LessonProof] = None,
        today: Optional[date] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            page (Optional[LessonPageFile]): The reader and writer of the page, a new one when ``None``.
            proof (Optional[LessonProof]): The proof of a closed lesson, a new one when ``None``.
            today (Optional[date]): The day of a new lesson, the day of the call when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.page = page if page else LessonPageFile()
        self.proof = proof if proof else LessonProof(root)
        self.today = today
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lessons(self) -> List[Lesson]:
        """Read the lessons of the project.

        Returns:
            List[Lesson]: The lessons, in page order, none when there is no page.

        Raises:
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
            SERuleModuleOffError: When the rules module is off.
            SERuleLessonPageUnreadableError: When the page exists out of shape.
        """
        settings = self.settings(self.harness())
        lessons = self.page.read(self.project_path(settings.lessons_file))
        self.logger.debug("Read %d lessons.", len(lessons))
        return lessons

    def add(
        self,
        title: str,
        seen: Optional[str] = None,
        what: Optional[str] = None,
        cause: Optional[str] = None,
    ) -> ExitCode:
        """Record a new open lesson under the next free number.

        Args:
            title (str): The one-line title.
            seen (Optional[str]): Where the gap was seen.
            what (Optional[str]): What happened.
            cause (Optional[str]): Why it happened.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SERuleLessonInputMissingError: When a value is missing or blank.
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
            SERuleModuleOffError: When the rules module is off.
            SERuleLessonPageUnreadableError: When the page exists out of shape.
        """
        given = {"title": title, "seen": seen, "what": what, "cause": cause}
        missing = [name for name, value in given.items() if value is None or not value.strip()]
        if missing:
            self.logger.error("A new lesson lacks %d of its values.", len(missing))
            raise SERuleLessonInputMissingError(
                f"Missing value: {', '.join(missing)}.", "Give the title, seen, what and cause of the lesson."
            )
        path = self.project_path(self.settings(self.harness()).lessons_file)
        lessons = self.page.read(path)
        lesson = Lesson.model_validate(
            {
                **given,
                "number": max((known.number for known in lessons), default=0) + 1,
                "date": (self.today or date.today()).isoformat(),
                "status": LessonStatus.OPEN,
            }
        )
        self.page.write(path, [*lessons, lesson])
        self.logger.info("Recorded lesson %s.", lesson.ident)
        self.console.text(self.ADDED.format(ident=lesson.ident, title=lesson.title))
        return ExitCode.SUCCESS

    def update(
        self,
        lesson_id: str,
        status: Optional[LessonStatus] = None,
        fix: Optional[str] = None,
        tests: Optional[List[str]] = None,
        rules: Optional[List[str]] = None,
    ) -> ExitCode:
        """Change a lesson, closing it only with its proof.

        Args:
            lesson_id (str): The ID of the lesson, as ``L-7``, in any case.
            status (Optional[LessonStatus]): The new status, kept when ``None``.
            fix (Optional[str]): The new fix, kept when ``None``.
            tests (Optional[List[str]]): The tests that replace the old ones, kept when ``None``.
            rules (Optional[List[str]]): The rules that replace the old ones, kept when ``None``.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``, or ``ExitCode.FAILURE`` when the lesson is closed without its proof.

        Raises:
            SERuleLessonUnknownError: When the ID is malformed or no lesson has it.
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
            SERuleModuleOffError: When the rules module is off.
            SERuleLessonPageUnreadableError: When the page exists out of shape.
            SERuleRegistryUnreadableError: When the proof needs a registry that cannot be read.
        """
        settings = self.settings(self.harness())
        path = self.project_path(settings.lessons_file)
        lessons = self.page.read(path)
        match = self.ID_PATTERN.fullmatch(lesson_id)
        number = int(match.group(1)) if match else None
        old = next((known for known in lessons if known.number == number), None)
        if old is None:
            self.logger.error("No lesson has the ID given.")
            raise SERuleLessonUnknownError(
                f"Unknown lesson: {lesson_id!r}.", "Give the ID of a listed lesson, as L-01."
            )
        changes: Dict[str, Union[LessonStatus, str, List[str], None]] = {
            "status": status,
            "fix": fix,
            "tests": tests,
            "rules": rules,
        }
        given = {name: value for name, value in changes.items() if value is not None}
        new = Lesson.model_validate({**old.model_dump(), **given})
        findings = self.proof.problems(new, settings) if new.status is LessonStatus.CLOSED else []
        if findings:
            for finding in findings:
                self.console.text(str(finding.subject))
            self.console.text(self.REFUSED.format(ident=old.ident, status=self.page.status_label(old.status)))
            self.logger.info("Left lesson %s unchanged for %d missing proofs.", old.ident, len(findings))
            return ExitCode.FAILURE
        self.page.write(path, [new if known.number == new.number else known for known in lessons])
        self.logger.info("Updated lesson %s.", new.ident)
        self.console.text(self.UPDATED.format(ident=new.ident, status=self.page.status_label(new.status)))
        return ExitCode.SUCCESS

    def show(self, open_only: bool = False) -> ExitCode:
        """Print one line for each lesson, writing nothing.

        Args:
            open_only (bool): Whether to leave out the closed lessons.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SERuleConfigRefusedError: When ``harness.yaml`` cannot be used.
            SERuleModuleOffError: When the rules module is off.
            SERuleLessonPageUnreadableError: When the page exists out of shape.
        """
        lessons = [lesson for lesson in self.lessons() if not open_only or lesson.status is not LessonStatus.CLOSED]
        for lesson in lessons:
            self.console.write(self.LINE.format(ident=lesson.ident, status=lesson.status.value, title=lesson.title))
        if not lessons:
            self.console.text(self.NONE)
        self.logger.info("Listed %d lessons.", len(lessons))
        return ExitCode.SUCCESS
