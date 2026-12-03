from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from bootstrap_harness.reports.lessons.commands.lessons_command import LessonsCommand
from bootstrap_harness.reports.lessons.lessons_page import LessonsPage
from bootstrap_harness.reports.lessons.models.enums import LessonStatus
from tests.harness.lessons.helpers import ADD, OPEN, PAGE, SCRIPT, TEST, a_tree


class TestLessonsCommand:
    def test_add_numbers_the_lesson_and_never_records_it_twice(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = a_tree(tmp_path / "root")
        command = LessonsCommand(root)
        assert command.handle(ADD) == 0
        assert command.handle(ADD) == 0
        second = ["add", "--title", "Another", "--seen", "s", "--what", "w", "--cause", "c", "--date", OPEN.date]
        assert command.handle(second) == 0
        assert capsys.readouterr().out.split() == ["L-01", "L-01", "L-02"]
        assert LessonsPage().read(root / PAGE)[0] == OPEN

    def test_a_lesson_is_closed_only_with_its_proof(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = a_tree(tmp_path / "root")
        command = LessonsCommand(root)
        command.handle(ADD)
        before = (root / PAGE).read_text(encoding="utf-8")
        assert command.handle(["update", "L-01", "--status", "closed", "--fix", "One lock per ticket."]) == 1
        assert (root / PAGE).read_text(encoding="utf-8") == before
        assert command.handle(["update", "L-01", "--status", "closed", "--test", TEST, "--rule", "tkt-7"]) == 1
        proven = ["update", "L-01", "--status", "closed", "--fix", "One lock per ticket.", "--test", TEST]
        assert command.handle([*proven, "--rule", "tkt-7"]) == 0
        [lesson] = LessonsPage().read(root / PAGE)
        assert (lesson.status, lesson.tests, lesson.rules) == (LessonStatus.CLOSED, (TEST,), ("TKT-7",))
        assert "without a fix" in capsys.readouterr().out

    def test_list_open_shows_what_is_still_to_fix(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = a_tree(tmp_path / "root")
        command = LessonsCommand(root)
        command.handle(ADD)
        command.handle(
            ["add", "--title", "Fine", "--seen", "s", "--what", "w", "--cause", "c", "--status", "by-design"]
        )
        capsys.readouterr()
        assert command.handle(["list", "--open"]) == 0
        assert capsys.readouterr().out == "L-01\t🔴 Open\tA check ran twice\n"

    def test_an_unknown_lesson_or_a_bar_in_a_title_is_refused(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        command = LessonsCommand(a_tree(tmp_path / "root"))
        assert command.handle(["update", "L-09", "--fix", "x"]) == 1
        assert command.handle(["add", "--title", "a | b", "--seen", "s", "--what", "w", "--cause", "c"]) == 1
        assert command.handle(["remove", "L-01"]) == 2
        assert "No lesson L-09" in capsys.readouterr().out

    def test_the_command_file_checks_the_repository_s_page(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "check"], capture_output=True, text=True, check=False)
        assert (result.returncode, result.stdout) == (0, "")
