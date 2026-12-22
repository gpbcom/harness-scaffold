from __future__ import annotations

# Standard library imports
import subprocess
from datetime import date
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.folder.folder import SpecFolder
from tests.module.lifecycle.tty import TtyProbe

ON = date(2026, 1, 5)


def _answered(topic: str, number: int) -> InterviewAnswer:
    return InterviewAnswer(
        id=f"{topic}.{number}",
        question=f"Question {number} of {topic}?",
        answer=f"Answer {number} of {topic}.",
        state=AnswerState.ANSWERED,
        given_by="Alex",
        on=ON,
    )


def _topics() -> List[InterviewTopic]:
    answered = [
        InterviewTopic(
            id=name,
            title=f"Topic {name}",
            part=InterviewPart.FUNCTIONAL,
            state=TopicState.ANSWERED,
            answers=[_answered(name, 1), _answered(name, 2)],
        )
        for name in ("t01", "t02")
    ]
    open_topics = [
        InterviewTopic(
            id=name,
            title=f"Topic {name}",
            part=InterviewPart.TECHNICAL,
            state=TopicState.OPEN,
            reason="Nobody knows yet.",
        )
        for name in ("t03", "t04")
    ]
    skipped = InterviewTopic(
        id="t05",
        title="Topic t05",
        part=InterviewPart.TECHNICAL,
        state=TopicState.NOT_APPLICABLE,
        reason="The project has no such part.",
    )
    return [*answered, *open_topics, skipped]


def a_draft_record() -> InterviewRecord:
    return InterviewRecord(
        project_name="demo",
        status=RecordStatus.DRAFT,
        catalogue_version="1",
        started=ON,
        ai_tool="claude-code",
        topics=_topics(),
    )


def a_confirmed_record() -> InterviewRecord:
    return a_draft_record().model_copy(
        update={"status": RecordStatus.CONFIRMED, "confirmed_by": "Alex", "confirmed_on": ON}
    )


def a_project(tmp_path: Path, record: InterviewRecord, ai_tool: bool = True) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    for arguments in (
        ["init", "-q"],
        ["config", "user.name", "Sample Author"],
        ["config", "user.email", "sample@example.com"],
        ["config", "core.autocrlf", "false"],
    ):
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
    tools = "ai-tools:\n- id: claude-code\n  scope: project\n" if ai_tool else "ai-tools: []\n"
    (root / "harness.yaml").write_text(
        "project:\n  name: demo\nlanguages:\n- python\ngit:\n  host: github\nproject-management:\n  tool: none\n"
        f"{tools}modules:\n  specs: true\n",
        encoding="utf-8",
    )
    SpecFolder(
        ScopeRoots(project=root, home=home), "1.0.0", assume_yes=True, console=TerminalConsole(probe=TtyProbe())
    ).init()
    InterviewRecordFile().write(root / InterviewRecordFile.RECORD_PATH, record)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "-m", "Initial commit"], cwd=root, check=True, capture_output=True)
    return root
