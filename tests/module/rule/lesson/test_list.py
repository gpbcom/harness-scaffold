from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.module.rule.lesson.lesson import LessonLog
from tests.module.lifecycle.tty import TtyProbe


class TestList:
    PAGE = "docs/tickets/LESSONS.md"
    LESSONS = (
        ("Still open", LessonStatus.OPEN),
        ("Now closed", LessonStatus.CLOSED),
        ("Habit only", LessonStatus.WORKED_AROUND),
        ("Expected", LessonStatus.BY_DESIGN),
    )

    def _log(self, root: Path, console: TerminalConsole, today: date) -> LessonLog:
        log = LessonLog(root, console=console, today=today)
        for number, (title, status) in enumerate(self.LESSONS, start=1):
            log.add(title, seen="Seen.", what="It happened.", cause="A cause.")
            log.update(f"L-{number}", status=status, fix="Named it.", tests=["tests/test_gap.py"], rules=["RULE-1"])
        return log

    def _listed(self, probe: TtyProbe, start: int) -> List[str]:
        return [line for line in probe.output.getvalue()[start:].splitlines() if "L-0" in line]

    def test_the_open_list_leaves_out_the_closed_lessons(
        self, lesson_project: Path, console: TerminalConsole, probe: TtyProbe, today: date
    ) -> None:
        log = self._log(lesson_project, console, today)
        start = len(probe.output.getvalue())

        assert log.show(open_only=True) == ExitCode.SUCCESS

        listed = self._listed(probe, start)
        assert len(listed) == 3
        assert "L-01  open  Still open" in listed[0]
        assert "L-03  worked-around  Habit only" in listed[1]
        assert "L-04  by-design  Expected" in listed[2]

    def test_the_list_prints_every_lesson_in_page_order(
        self, lesson_project: Path, console: TerminalConsole, probe: TtyProbe, today: date
    ) -> None:
        log = self._log(lesson_project, console, today)
        start = len(probe.output.getvalue())

        assert log.show() == ExitCode.SUCCESS

        listed = self._listed(probe, start)
        assert len(listed) == 4
        assert "L-02  closed  Now closed" in listed[1]

    def test_listing_never_writes_the_page(self, lesson_project: Path, console: TerminalConsole, today: date) -> None:
        log = self._log(lesson_project, console, today)
        page = lesson_project / self.PAGE
        before = (page.read_bytes(), page.stat().st_mtime_ns)

        log.show()
        log.show(open_only=True)

        assert (page.read_bytes(), page.stat().st_mtime_ns) == before

    def test_a_project_with_no_page_says_there_is_no_lesson_and_creates_no_file(
        self, lesson_project: Path, console: TerminalConsole, probe: TtyProbe, today: date
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)

        assert log.show() == ExitCode.SUCCESS
        assert log.show(open_only=True) == ExitCode.SUCCESS

        assert LessonLog.NONE in probe.output.getvalue()
        assert log.lessons() == []
        assert not (lesson_project / self.PAGE).exists()
