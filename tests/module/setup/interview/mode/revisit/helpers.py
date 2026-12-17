from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Optional, Tuple

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.mode.revisit.revisit import InterviewRevisit
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.sample_source import SampleQuestionSource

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
