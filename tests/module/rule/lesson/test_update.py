from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.module.rule.lesson.exception import SERuleLessonUnknownError
from hscaffold.module.rule.lesson.lesson import LessonLog
from tests.module.lifecycle.tty import TtyProbe


class TestUpdate:
    PAGE = "docs/tickets/LESSONS.md"

    def _log(self, root: Path, console: TerminalConsole, today: date) -> LessonLog:
        log = LessonLog(root, console=console, today=today)
        log.add("A gap", seen="Seen.", what="It happened.", cause="A cause.")
        return log

    def test_a_lesson_is_closed_with_its_fix_its_test_and_its_rule(
        self, lesson_project: Path, console: TerminalConsole, probe: TtyProbe, today: date
    ) -> None:
        log = self._log(lesson_project, console, today)

        code = log.update(
            "L-01", status=LessonStatus.CLOSED, fix="Named it.", tests=["tests/test_gap.py"], rules=["RULE-1"]
        )

        assert code == ExitCode.SUCCESS
        lesson = log.lessons()[0]
        assert (lesson.status, lesson.fix) == (LessonStatus.CLOSED, "Named it.")
        assert (lesson.tests, lesson.rules) == (["tests/test_gap.py"], ["RULE-1"])
        output = " ".join(probe.output.getvalue().split())
        assert "Updated L-01:" in output
        assert "Closed." in output

    @pytest.mark.parametrize(
        ("fix", "tests", "rules"),
        [
            (None, ["tests/test_gap.py"], ["RULE-1"]),
            ("Named it.", None, ["RULE-1"]),
            ("Named it.", ["tests/test_missing.py"], ["RULE-1"]),
            ("Named it.", ["tests/test_other.py"], ["RULE-1"]),
            ("Named it.", ["tests/test_gap.py"], None),
        ],
    )
    def test_closing_without_its_proof_fails_and_changes_nothing(
        self,
        lesson_project: Path,
        console: TerminalConsole,
        probe: TtyProbe,
        today: date,
        fix: Optional[str],
        tests: Optional[List[str]],
        rules: Optional[List[str]],
    ) -> None:
        log = self._log(lesson_project, console, today)
        before = (lesson_project / self.PAGE).read_bytes()
        start = len(probe.output.getvalue())

        code = log.update("L-01", status=LessonStatus.CLOSED, fix=fix, tests=tests, rules=rules)

        assert code == ExitCode.FAILURE
        assert (lesson_project / self.PAGE).read_bytes() == before
        output = probe.output.getvalue()[start:]
        flat = " ".join(output.split())
        assert "L-01 stays" in flat
        assert "Open: it cannot be closed without its proof. Exit code 1." in flat
        assert [line for line in output.splitlines() if "L-01" in line and "stays" not in line]

    def test_a_lesson_is_worked_around_with_no_test_and_is_not_closed(
        self, lesson_project: Path, console: TerminalConsole, today: date
    ) -> None:
        log = self._log(lesson_project, console, today)

        assert log.update("L-01", status=LessonStatus.WORKED_AROUND) == ExitCode.SUCCESS

        assert log.lessons()[0].status == LessonStatus.WORKED_AROUND

    def test_a_lesson_is_by_design_with_no_test(
        self, lesson_project: Path, console: TerminalConsole, today: date
    ) -> None:
        log = self._log(lesson_project, console, today)

        assert log.update("L-01", status=LessonStatus.BY_DESIGN) == ExitCode.SUCCESS

        assert log.lessons()[0].status == LessonStatus.BY_DESIGN

    @pytest.mark.parametrize("lesson_id", ["L-99", "L-", "L-abc", "L-1x", "99", "RULE-1", ""])
    def test_an_unknown_or_malformed_id_is_refused_and_changes_nothing(
        self, lesson_project: Path, console: TerminalConsole, today: date, lesson_id: str
    ) -> None:
        log = self._log(lesson_project, console, today)
        before = (lesson_project / self.PAGE).read_bytes()

        with pytest.raises(SERuleLessonUnknownError) as caught:
            log.update(lesson_id, status=LessonStatus.BY_DESIGN)

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert (lesson_project / self.PAGE).read_bytes() == before

    @pytest.mark.parametrize("lesson_id", ["L-01", "L-1", "l-01", "l-1"])
    def test_an_id_is_matched_by_its_number_whatever_its_case(
        self, lesson_project: Path, console: TerminalConsole, today: date, lesson_id: str
    ) -> None:
        log = self._log(lesson_project, console, today)

        assert log.update(lesson_id, status=LessonStatus.BY_DESIGN) == ExitCode.SUCCESS

        assert log.lessons()[0].status == LessonStatus.BY_DESIGN

    def test_the_tests_and_rules_given_replace_the_old_ones(
        self, lesson_project: Path, console: TerminalConsole, today: date
    ) -> None:
        log = self._log(lesson_project, console, today)
        log.update("L-01", tests=["tests/test_other.py"], rules=["RULE-9"])

        log.update("L-01", tests=["tests/test_gap.py"], rules=["RULE-1"])

        lesson = log.lessons()[0]
        assert (lesson.tests, lesson.rules) == (["tests/test_gap.py"], ["RULE-1"])

    def test_a_value_not_given_is_kept(self, lesson_project: Path, console: TerminalConsole, today: date) -> None:
        log = self._log(lesson_project, console, today)
        log.update("L-01", fix="Named it.", tests=["tests/test_gap.py"], rules=["RULE-1"])

        log.update("L-01", status=LessonStatus.WORKED_AROUND)

        lesson = log.lessons()[0]
        assert (lesson.fix, lesson.tests, lesson.rules) == ("Named it.", ["tests/test_gap.py"], ["RULE-1"])
