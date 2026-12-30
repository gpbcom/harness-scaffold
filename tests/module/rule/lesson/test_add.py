from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Callable, Dict, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.module.rule.lesson.exception import (
    SERuleLessonInputMissingError,
    SERuleLessonPageUnreadableError,
)
from hscaffold.module.rule.lesson.lesson import LessonLog
from tests.module.lifecycle.tty import TtyProbe


class TestAdd:
    PAGE = "docs/tickets/LESSONS.md"
    INPUT: Dict[str, str] = {
        "title": "A check never run",
        "seen": "A ticket stopped.",
        "what": "The worker never ran the check.",
        "cause": "The brief did not name it.",
    }

    def test_the_first_add_creates_the_page_with_the_first_lesson(
        self, lesson_project: Path, console: TerminalConsole, probe: TtyProbe, today: date
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)

        assert log.add(**self.INPUT) == ExitCode.SUCCESS

        page = (lesson_project / self.PAGE).read_text(encoding="utf-8")
        assert "| [L-01](#l-01) | 2026-12-29 | A check never run |" in page
        assert '<a id="l-01"></a>' in page
        assert "L-01: A check never run" in page
        assert "- **Status:**" in page
        assert "Open" in page
        lesson = log.lessons()[0]
        assert (lesson.ident, lesson.date, lesson.status) == ("L-01", "2026-12-29", LessonStatus.OPEN)
        assert (lesson.seen, lesson.what, lesson.cause) == (
            self.INPUT["seen"],
            self.INPUT["what"],
            self.INPUT["cause"],
        )
        assert "Recorded L-01: A check never run." in " ".join(probe.output.getvalue().split())

    def test_a_second_add_gives_the_next_number(
        self, lesson_project: Path, console: TerminalConsole, today: date
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)
        log.add(**self.INPUT)

        log.add(**{**self.INPUT, "title": "Another gap"})

        assert [lesson.ident for lesson in log.lessons()] == ["L-01", "L-02"]
        assert log.lessons()[1].title == "Another gap"

    def test_a_lesson_removed_by_hand_never_gives_its_number_back_to_the_next(
        self, lesson_project: Path, console: TerminalConsole, today: date
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)
        for title in ("First", "Second", "Third"):
            log.add(**{**self.INPUT, "title": title})
        page = lesson_project / self.PAGE
        lines = page.read_text(encoding="utf-8").split("\n")
        lines = [line for line in lines if not line.startswith("| [L-02]")]
        start = next(index for index, line in enumerate(lines) if '<a id="l-02">' in line)
        end = next(index for index, line in enumerate(lines) if '<a id="l-03">' in line)
        page.write_text("\n".join(lines[:start] + lines[end:]), encoding="utf-8")

        log.add(**{**self.INPUT, "title": "Fourth"})

        assert [lesson.ident for lesson in log.lessons()] == ["L-01", "L-03", "L-04"]

    @pytest.mark.parametrize("field", ["seen", "what", "cause"])
    @pytest.mark.parametrize("value", [None, "", "   "])
    def test_a_missing_or_blank_input_is_refused_and_writes_nothing(
        self, lesson_project: Path, console: TerminalConsole, today: date, field: str, value: Optional[str]
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)
        given: Dict[str, Optional[str]] = {name: self.INPUT[name] for name in ("seen", "what", "cause")}
        given[field] = value

        with pytest.raises(SERuleLessonInputMissingError) as caught:
            log.add(self.INPUT["title"], **given)

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert not (lesson_project / self.PAGE).exists()

    @pytest.mark.parametrize("value", ["", "   "])
    def test_a_blank_title_is_refused_and_writes_nothing(
        self, lesson_project: Path, console: TerminalConsole, today: date, value: str
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)

        with pytest.raises(SERuleLessonInputMissingError) as caught:
            log.add(value, seen=self.INPUT["seen"], what=self.INPUT["what"], cause=self.INPUT["cause"])

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert not (lesson_project / self.PAGE).exists()

    @pytest.mark.parametrize(
        ("old", "new"),
        [("**Cause:**", "**Reason:**"), ("**Seen:**", "Seen:")],
    )
    def test_a_page_out_of_shape_is_refused_and_left_unchanged(
        self, lesson_project: Path, console: TerminalConsole, today: date, old: str, new: str
    ) -> None:
        log = LessonLog(lesson_project, console=console, today=today)
        log.add(**self.INPUT)
        page = lesson_project / self.PAGE
        page.write_bytes(page.read_bytes().replace(old.encode("utf-8"), new.encode("utf-8")))
        before = page.read_bytes()

        with pytest.raises(SERuleLessonPageUnreadableError):
            log.add(**{**self.INPUT, "title": "Another gap"})

        assert page.read_bytes() == before

    def test_the_same_adds_in_two_fresh_projects_give_the_same_bytes(
        self,
        tmp_path: Path,
        write_project: Callable[[Path], Path],
        console: TerminalConsole,
        today: date,
    ) -> None:
        pages = []
        for name in ("one", "two"):
            root = write_project(tmp_path / name)
            log = LessonLog(root, console=console, today=today)
            log.add(**self.INPUT)
            log.add(**{**self.INPUT, "title": "Another gap"})
            pages.append((root / self.PAGE).read_bytes())

        assert pages[0] == pages[1]
