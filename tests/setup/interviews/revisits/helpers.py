from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Optional, Tuple

from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.models.config.ai_tools.enums import AiToolId
from hscaffold.models.interviews.questions.question import InterviewQuestion
from hscaffold.models.interviews.records.enums import RecordStatus
from hscaffold.models.interviews.records.record import InterviewRecord
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.setup.interviews.answers.interview_answer_recorder import AnswerRecorder
from hscaffold.modules.setup.interviews.records.interview_record_file import InterviewRecordFile
from hscaffold.modules.setup.interviews.revisits.interview_revisit import InterviewRevisit
from hscaffold.terminal.consoles.console import TerminalConsole
from tests.lifecycle.tty import TtyProbe
from tests.setup.interviews.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)
LATER = date(2026, 12, 9)


def question(topic_id: str) -> InterviewQuestion:
    return SampleQuestionSource().questions(topic_id)[0]


def confirmed_record() -> InterviewRecord:
    source = SampleQuestionSource()
    recorder = AnswerRecorder()
    record = recorder.begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())
    record = recorder.choose(record, question("TT-02"), "github", "Ana", DAY)
    record = recorder.type_answer(record, question("FT-01"), "A tool for invoices.", "Ana", DAY)
    return record.model_copy(
        update={"status": RecordStatus.CONFIRMED, "confirmed_by": "Ana", "confirmed_on": date(2026, 12, 4)}
    )


class Project:
    def __init__(self, tmp_path: Path) -> None:
        self.roots = ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")
        self.roots.project.mkdir()
        self.roots.home.mkdir()
        self.probe = TtyProbe()
        self.record_path = self.roots.project / "docs" / "INTERVIEW.md"
        self.harness_path = self.roots.project / "harness.yaml"
        self.record_path.parent.mkdir()
        InterviewRecordFile().write(self.record_path, confirmed_record())
        config = HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        HarnessConfigFile().write(config, self.harness_path)

    def revisit(self, tool: Optional[AiToolId] = None) -> InterviewRevisit:
        return InterviewRevisit(self.roots, tool, LATER, console=TerminalConsole(probe=self.probe))

    def bytes(self) -> Tuple[bytes, bytes]:
        return self.record_path.read_bytes(), self.harness_path.read_bytes()
