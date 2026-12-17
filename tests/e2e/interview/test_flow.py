from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import sysconfig
from datetime import date
from pathlib import Path
from typing import List, Optional, Tuple

import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.config.carrier import InterviewKeyCarrier
from hscaffold.module.setup.interview.answer.config.config import InterviewAnswers
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.mode.resume.resume import InterviewResume
from hscaffold.module.setup.interview.mode.revisit.revisit import InterviewRevisit
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.e2e.generation.helpers import plain_console, roots
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)
WIZARD_ANSWERS = ["", "", "", "", "", "", "3", ""]


class TestInterviewFlow:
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
            timeout=120,
            env={**os.environ, **self.ENVIRONMENT, "HOME": str(home)},
            check=False,
        )
        text = (result.stdout + result.stderr).decode("utf-8", errors="replace")
        return result.returncode, " ".join(text.split())

    def _record(
        self, answered: int = 0, settle: bool = False, status: Optional[RecordStatus] = None
    ) -> InterviewRecord:
        source = SampleQuestionSource()
        recorder = AnswerRecorder()
        record = recorder.begin("demo-project", source.catalogue_version(), "claude-code", DAY, source.topics())
        count = 3 if settle else answered
        if count >= 1:
            record = recorder.choose(record, source.questions("TT-01")[0], "python", "Ana", DAY)
        if count >= 2:
            record = recorder.choose(record, source.questions("TT-02")[0], "github", "Ana", DAY)
        if count >= 3:
            record = recorder.leave_open(record, source.questions("FT-01")[0], "Waiting for the sponsor.", "Ana", DAY)
        if status is not None:
            record = record.model_copy(update={"status": status})
        return record

    def _write(self, folder: Path, record: InterviewRecord) -> Path:
        path = folder / "docs" / "INTERVIEW.md"
        InterviewRecordFile().write(path, record)
        return path

    def _confirmed(self) -> InterviewRecord:
        record = self._record(settle=True, status=RecordStatus.CONFIRMED)
        return record.model_copy(update={"confirmed_by": "Ana", "confirmed_on": DAY})

    def test_a_record_with_a_pending_topic_fails_the_check_and_names_the_topic(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        self._write(scope.project, self._record(answered=1))
        code, output = self._run(["interview", "--report"], scope.project)
        assert code != 0
        assert "TT-02" in output

    def test_a_settled_confirmed_record_shows_its_coverage_and_passes_the_check(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        self._write(scope.project, self._confirmed())
        code, output = self._run(["interview", "--report"], scope.project)
        assert code == 0
        assert "not confirmed" not in output
        assert "Interview coverage" in output or "demo-project" in output

    def test_an_unconfirmed_record_says_that_it_is_not_confirmed(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        self._write(scope.project, self._record(settle=True))
        code, output = self._run(["interview", "--report"], scope.project)
        assert code == 0
        assert "not confirmed" in output

    def test_a_killed_interview_resumes_at_the_next_unanswered_question(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        path = self._write(scope.project, self._record(answered=1))
        stray = path.parent / ".INTERVIEW.md.killed.tmp"
        stray.write_text("half a record", encoding="utf-8")
        before = path.read_bytes()
        record = InterviewRecordFile().read(path)
        console = TerminalConsole(probe=TtyProbe("", interactive=True))
        question = InterviewResume(scope, SampleQuestionSource(), console=console).next_question(record)
        assert question is not None
        assert question.id == "FT-01.1"
        assert path.read_bytes() == before
        assert InterviewRecordFile().read(path) == record

    def test_a_record_with_every_topic_settled_has_no_next_question(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        path = self._write(scope.project, self._record(settle=True))
        console, _ = plain_console()
        resume = InterviewResume(scope, SampleQuestionSource(), console=console)
        assert resume.next_question(InterviewRecordFile().read(path)) is None

    def test_a_confirmed_record_revisited_keeps_the_old_answer_and_returns_to_review(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        path = self._write(scope.project, self._confirmed())
        question = SampleQuestionSource().questions("TT-02")[0]
        assert InterviewRevisit(scope).save(question, "gitlab", "Ana") is True
        record = InterviewRecordFile().read(path)
        topic = record.topic("TT-02")
        assert topic is not None
        assert record.status == RecordStatus.IN_REVIEW
        assert topic.answers[0].answer == "GitLab"
        assert [item.answer for item in topic.answers[0].history] == ["GitHub"]

    def test_a_scripted_interview_carries_its_keys_and_the_wizard_does_not_ask_them(self, tmp_path: Path) -> None:
        scope = roots(tmp_path)
        source = SampleQuestionSource()
        recorder = AnswerRecorder()
        record = recorder.begin("demo-project", source.catalogue_version(), "claude-code", DAY, source.topics())
        record = recorder.choose(record, source.questions("TT-01")[0], "python", "Ana", DAY)
        record = recorder.choose(record, source.questions("TT-02")[0], "gitlab", "Ana", DAY)
        self._write(scope.project, record)
        InterviewKeyCarrier().carry(record, scope.project)
        data = yaml.safe_load((scope.project / "harness.yaml").read_text(encoding="utf-8"))
        assert "languages" in data
        assert data["git"]["host"] == "gitlab"
        answers = InterviewAnswers().read(scope.project)
        assert "languages" in answers.from_interview
        assert "git" in answers.from_interview
        probe = TtyProbe("".join(f"{line}\n" for line in WIZARD_ANSWERS), interactive=True)
        wizard = SetupWizard(
            folder=scope.project,
            version="0.1.0",
            registry=Registry(),
            console=TerminalConsole(probe=probe),
            built_modules=("tickets", "specs", "board", "rules", "qa"),
        )
        assert asyncio.run(wizard.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert "Which Git host?" not in text
        assert text.count("[from the interview]") >= 2
