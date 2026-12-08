from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from datetime import date
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.commands.interviews.interview import InterviewCommand
from hscaffold.modules.setup.interviews.answers.interview_answer_recorder import AnswerRecorder
from hscaffold.modules.setup.interviews.records.interview_record_file import InterviewRecordFile
from tests.setup.interviews.sample_source import SampleQuestionSource


class TestInterviewCommand:
    ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}

    def _run(self, arguments: List[str], folder: Path) -> Tuple[int, str]:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None
        home = folder.parent / "home"
        home.mkdir(exist_ok=True)
        result = subprocess.run(
            [script, *arguments],
            cwd=folder,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=60,
            env={**os.environ, **self.ENVIRONMENT, "HOME": str(home)},
            check=False,
        )
        return result.returncode, (result.stdout + result.stderr).decode("utf-8", errors="replace")

    def test_the_command_is_named_interview(self) -> None:
        assert InterviewCommand.NAME == "interview"

    def test_without_a_terminal_it_exits_2_and_writes_nothing(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        code, output = self._run(["interview"], folder)
        assert code == 2
        assert "needs a person" in " ".join(output.split())
        assert not (folder / "docs" / "INTERVIEW.md").exists()
        assert not (folder / ".claude").exists()
        assert list(folder.iterdir()) == []

    def test_the_main_help_lists_the_command(self, tmp_path: Path) -> None:
        code, output = self._run(["--help"], tmp_path)
        assert code == 0
        assert "interview" in output

    @pytest.mark.parametrize("expected", ["--tool", "Usage:"])
    def test_the_command_help_lists_its_option(self, tmp_path: Path, expected: str) -> None:
        code, output = self._run(["interview", "--help"], tmp_path)
        assert code == 0
        assert expected in output

    @pytest.mark.parametrize("expected", ["--report", "--resume", "--review", "--topic"])
    def test_the_command_help_lists_the_mode_options(self, tmp_path: Path, expected: str) -> None:
        code, output = self._run(["interview", "--help"], tmp_path)
        assert code == 0
        assert expected in output

    def _write_record(self, folder: Path, settled: bool) -> Path:
        source = SampleQuestionSource()
        recorder = AnswerRecorder()
        today = date(2026, 12, 3)
        record = recorder.begin("acme-api", source.catalogue_version(), "claude-code", today, source.topics())
        if settled:
            first, second, third = (source.questions(topic.id)[0] for topic in source.topics())
            record = recorder.leave_open(record, first, "waiting for the budget", "ana", today)
            record = recorder.choose(record, second, "python", "ana", today)
            record = recorder.not_applicable(record, third, "no Git host needed", "ana", today)
        target = folder / "docs" / "INTERVIEW.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        InterviewRecordFile().write(target, record)
        return target

    def test_a_report_with_a_pending_topic_exits_1_and_names_it(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        self._write_record(folder, settled=False)
        code, output = self._run(["interview", "--report"], folder)
        assert code == 1
        assert "FT-01" in output

    def test_a_report_of_a_settled_record_exits_0_and_shows_the_coverage(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        self._write_record(folder, settled=True)
        code, output = self._run(["interview", "--report"], folder)
        assert code == 0
        assert "coverage" in output.lower()

    def test_a_report_of_an_unconfirmed_record_says_so(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        self._write_record(folder, settled=True)
        code, output = self._run(["interview", "--report"], folder)
        assert code == 0
        assert "not confirmed" in " ".join(output.lower().split())

    def test_a_report_without_a_record_exits_non_zero_with_a_message(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        code, output = self._run(["interview", "--report"], folder)
        assert code != 0
        assert output.strip()
        assert not (folder / "docs").exists()

    @pytest.mark.parametrize("option", ["--resume", "--review"])
    def test_resume_and_review_without_a_terminal_exit_2_and_write_nothing(self, tmp_path: Path, option: str) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        target = self._write_record(folder, settled=False)
        before = target.read_bytes()
        code, output = self._run(["interview", option], folder)
        assert code == 2
        assert output.strip()
        assert target.read_bytes() == before
        assert [path.name for path in folder.iterdir()] == ["docs"]
        assert [path.name for path in (folder / "docs").iterdir()] == ["INTERVIEW.md"]

    def test_two_modes_at_once_exit_2(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        target = self._write_record(folder, settled=True)
        before = target.read_bytes()
        code, output = self._run(["interview", "--report", "--resume"], folder)
        assert code == 2
        assert output.strip()
        assert target.read_bytes() == before
