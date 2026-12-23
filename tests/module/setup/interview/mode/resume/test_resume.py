from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Callable, List, Optional, Tuple

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import SEInterviewError
from hscaffold.module.setup.interview.mode.resume.resume import InterviewResume
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.sample_source import SampleQuestionSource
from tests.module.spec.data.model.gate.helpers import COMPLETE, NOW, a_record

DAY = date(2026, 12, 3)
LATER = date(2026, 12, 4)

ResumeBuilder = Callable[..., Tuple[InterviewResume, TtyProbe]]


def question(topic_id: str) -> InterviewQuestion:
    return SampleQuestionSource().questions(topic_id)[0]


def fresh() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


def with_state(record: InterviewRecord, topic_id: str, state: TopicState) -> InterviewRecord:
    topics = [topic.model_copy(update={"state": state}) if topic.id == topic_id else topic for topic in record.topics]
    return record.model_copy(update={"topics": topics})


def all_answered() -> InterviewRecord:
    record = fresh()
    for topic_id in ("FT-01", "TT-01", "TT-02"):
        record = with_state(record, topic_id, TopicState.ANSWERED)
    return record


class TestInterviewResume:
    @pytest.fixture
    def roots(self, tmp_path: Path) -> ScopeRoots:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        return ScopeRoots(project=project, home=home)

    @pytest.fixture
    def record_path(self, roots: ScopeRoots) -> Path:
        return roots.project / InterviewRecordFile.RECORD_PATH

    @pytest.fixture
    def build(self, roots: ScopeRoots) -> ResumeBuilder:
        def make(
            interactive: bool = True, with_source: bool = True, tool: Optional[AiToolId] = None
        ) -> Tuple[InterviewResume, TtyProbe]:
            probe = TtyProbe(interactive=interactive)
            resume = InterviewResume(
                roots,
                SampleQuestionSource() if with_source else None,
                tool,
                TerminalConsole(probe=probe),
            )
            return resume, probe

        return make

    def test_the_next_topic_is_the_first_in_progress_one(self, roots: ScopeRoots) -> None:
        record = with_state(fresh(), "TT-01", TopicState.IN_PROGRESS)
        topic = InterviewResume(roots).next_topic(record)
        assert topic is not None
        assert topic.id == "TT-01"

    def test_the_next_topic_is_the_first_pending_one_without_one_in_progress(self, roots: ScopeRoots) -> None:
        record = AnswerRecorder().type_answer(fresh(), question("FT-01"), "An invoice tool.", "Ana", DAY)
        topic = InterviewResume(roots).next_topic(record)
        assert topic is not None
        assert topic.id == "TT-01"

    def test_the_next_topic_is_the_first_to_review_one_when_none_is_pending(self, roots: ScopeRoots) -> None:
        record = with_state(all_answered(), "TT-01", TopicState.TO_REVIEW)
        topic = InterviewResume(roots).next_topic(record)
        assert topic is not None
        assert topic.id == "TT-01"

    def test_there_is_no_next_topic_when_every_topic_has_a_state(self, roots: ScopeRoots) -> None:
        assert InterviewResume(roots).next_topic(all_answered()) is None

    def test_the_next_question_is_the_first_one_of_the_next_topic(self, roots: ScopeRoots) -> None:
        next_question = InterviewResume(roots, SampleQuestionSource()).next_question(fresh())
        assert next_question is not None
        assert next_question.id == "FT-01.1"

    @pytest.mark.parametrize("state", ["answered", "open", "not-applicable"])
    def test_an_answered_question_is_skipped(self, roots: ScopeRoots, state: str) -> None:
        recorder = AnswerRecorder()
        record = fresh()
        match state:
            case "answered":
                record = recorder.choose(record, question("TT-01"), "python", "Ana", DAY)
            case "open":
                record = recorder.leave_open(record, question("TT-01"), "Undecided.", "Ana", DAY)
            case _:
                record = recorder.not_applicable(record, question("TT-01"), "No code.", "Ana", DAY)
        record = with_state(record, "FT-01", TopicState.ANSWERED)
        record = with_state(record, "TT-01", TopicState.IN_PROGRESS)
        assert InterviewResume(roots, SampleQuestionSource()).next_question(record) is None

    def test_a_proposed_question_is_still_to_ask(self, roots: ScopeRoots) -> None:
        record = AnswerRecorder().propose(fresh(), question("TT-02"), "GitHub", "scan", ".git/config", DAY)
        record = with_state(record, "FT-01", TopicState.ANSWERED)
        record = with_state(record, "TT-01", TopicState.ANSWERED)
        next_question = InterviewResume(roots, SampleQuestionSource()).next_question(record)
        assert next_question is not None
        assert next_question.id == "TT-02.1"

    def test_there_is_no_next_question_without_a_source(self, roots: ScopeRoots) -> None:
        assert InterviewResume(roots).next_question(fresh()) is None

    def test_after_one_answer_the_next_question_shown_is_the_next_one_and_the_record_is_unchanged(
        self, build: ResumeBuilder, record_path: Path
    ) -> None:
        record = AnswerRecorder().type_answer(fresh(), question("FT-01"), "An invoice tool.", "Ana", DAY)
        InterviewRecordFile().write(record_path, record)
        before = record_path.read_bytes()
        resume, probe = build()
        assert resume.resume() == ExitCode.SUCCESS
        shown = probe.output.getvalue()
        assert "Next question: TT-01.1" in shown
        assert "Which languages will the project use?" in shown
        assert record_path.read_bytes() == before

    def test_the_earlier_answers_of_an_in_progress_topic_are_shown(
        self, build: ResumeBuilder, record_path: Path
    ) -> None:
        record = AnswerRecorder().propose(fresh(), question("TT-02"), "GitHub", "scan", ".git/config", DAY)
        InterviewRecordFile().write(record_path, record)
        resume, probe = build()
        resume.resume()
        shown = probe.output.getvalue()
        lines = [line for line in shown.splitlines() if "TT-02.1" in line and "GitHub" in line]
        assert any("proposed" in line for line in lines)
        assert "Next question: TT-02.1" in shown

    def test_the_coverage_is_shown(self, build: ResumeBuilder, record_path: Path) -> None:
        InterviewRecordFile().write(record_path, fresh())
        resume, probe = build()
        resume.resume()
        shown = probe.output.getvalue()
        assert "Interview coverage" in shown
        assert "Functional" in shown
        assert "Technical" in shown

    def test_the_latest_answer_is_named_with_its_date(self, build: ResumeBuilder, record_path: Path) -> None:
        recorder = AnswerRecorder()
        record = recorder.type_answer(fresh(), question("FT-01"), "An invoice tool.", "Ana", DAY)
        record = recorder.choose(record, question("TT-01"), "python", "Ana", LATER)
        InterviewRecordFile().write(record_path, record)
        resume, probe = build()
        resume.resume()
        lines = [line for line in probe.output.getvalue().splitlines() if line.startswith("Last answer:")]
        assert len(lines) == 1
        assert "2026-12-04" in lines[0]

    def test_answered_keys_are_carried_into_harness_yaml(
        self, build: ResumeBuilder, roots: ScopeRoots, record_path: Path
    ) -> None:
        recorder = AnswerRecorder()
        record = recorder.choose(fresh(), question("TT-01"), "python", "Ana", DAY)
        record = recorder.choose(record, question("TT-02"), "gitlab", "Ana", DAY)
        InterviewRecordFile().write(record_path, record)
        resume, probe = build()
        resume.resume()
        data = yaml.safe_load((roots.project / "harness.yaml").read_text(encoding="utf-8"))
        assert data["languages"] == ["python"]
        assert data["git"]["host"] == "gitlab"
        assert "Wrote git.host to harness.yaml." in probe.output.getvalue()

    def test_a_key_changed_by_hand_is_listed_as_a_difference_and_not_overwritten(
        self, build: ResumeBuilder, roots: ScopeRoots, record_path: Path
    ) -> None:
        config = HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        harness_path = roots.project / "harness.yaml"
        HarnessConfigFile().write(config, harness_path)
        before = harness_path.read_bytes()
        record = AnswerRecorder().choose(fresh(), question("TT-02"), "gitlab", "Ana", DAY)
        InterviewRecordFile().write(record_path, record)
        resume, probe = build()
        assert resume.resume() == ExitCode.SUCCESS
        assert "harness.yaml and the record differ on git.host" in probe.output.getvalue()
        assert harness_path.read_bytes() == before

    def test_a_confirmed_record_offers_the_revisit_and_writes_nothing(
        self, build: ResumeBuilder, roots: ScopeRoots, record_path: Path
    ) -> None:
        record = AnswerRecorder().choose(fresh(), question("TT-02"), "gitlab", "Ana", DAY)
        InterviewRecordFile().write(
            record_path,
            record.model_copy(update={"status": RecordStatus.CONFIRMED, "confirmed_by": "Ana", "confirmed_on": DAY}),
        )
        before = record_path.read_bytes()
        resume, probe = build()
        assert resume.resume() == ExitCode.SUCCESS
        assert InterviewResume.CONFIRMED in probe.output.getvalue()
        assert record_path.read_bytes() == before
        assert not (roots.project / "harness.yaml").exists()

    def test_with_no_terminal_nothing_is_read_or_written(
        self, build: ResumeBuilder, roots: ScopeRoots, record_path: Path
    ) -> None:
        record = AnswerRecorder().choose(fresh(), question("TT-02"), "gitlab", "Ana", DAY)
        InterviewRecordFile().write(record_path, record)
        before = record_path.read_bytes()
        resume, probe = build(interactive=False)
        with pytest.raises(SETerminalNonInteractiveError):
            resume.resume()
        assert probe.output.getvalue() == ""
        assert record_path.read_bytes() == before
        assert not (roots.project / "harness.yaml").exists()

    def test_with_no_terminal_a_missing_record_is_not_looked_for(self, build: ResumeBuilder) -> None:
        resume, _ = build(interactive=False)
        with pytest.raises(SETerminalNonInteractiveError):
            resume.resume()

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [("conflict", "SEInterviewRecordConflicted"), ("unparsable", "SEInterviewRecordUnparsable")],
    )
    def test_a_broken_record_raises_its_error_and_the_file_is_unchanged(
        self, build: ResumeBuilder, roots: ScopeRoots, record_path: Path, kind: str, expected: str
    ) -> None:
        record = AnswerRecorder().choose(fresh(), question("TT-02"), "gitlab", "Ana", DAY)
        InterviewRecordFile().write(record_path, record)
        text = record_path.read_text(encoding="utf-8")
        if kind == "conflict":
            text = text.replace("## Next step", "<<<<<<< HEAD\n## Next step", 1)
        else:
            text = text.replace("```yaml", "```text", 1)
        record_path.write_text(text, encoding="utf-8")
        before = record_path.read_bytes()
        resume, _ = build()
        with pytest.raises(SEInterviewError) as raised:
            resume.resume()
        assert type(raised.value).__name__ == expected
        assert record_path.read_bytes() == before
        assert not (roots.project / "harness.yaml").exists()

    def test_with_no_source_the_next_topic_is_named(self, build: ResumeBuilder, record_path: Path) -> None:
        InterviewRecordFile().write(record_path, fresh())
        resume, probe = build(with_source=False)
        assert resume.resume() == ExitCode.SUCCESS
        shown = probe.output.getvalue()
        assert "Next topic: FT-01 Product vision" in shown
        assert "Next question:" not in shown

    def test_when_every_topic_has_a_state_the_review_is_suggested(
        self, build: ResumeBuilder, record_path: Path
    ) -> None:
        InterviewRecordFile().write(record_path, all_answered())
        resume, probe = build()
        resume.resume()
        assert InterviewResume.ALL_STATED in probe.output.getvalue()

    @pytest.mark.parametrize("tool", [None, AiToolId.CODEX])
    def test_the_next_step_names_the_tool(
        self, build: ResumeBuilder, record_path: Path, tool: Optional[AiToolId]
    ) -> None:
        InterviewRecordFile().write(record_path, fresh())
        resume, probe = build(tool=tool)
        resume.resume()
        name = "claude-code" if tool is None else tool.value
        assert f"Next: start the interview skill in {name}." in probe.output.getvalue()

    @pytest.mark.parametrize("storage", [TopicState.PENDING, TopicState.IN_PROGRESS, TopicState.TO_REVIEW])
    def test_the_next_topic_skips_the_storage_topics_while_the_gate_waits(
        self, roots: ScopeRoots, storage: TopicState
    ) -> None:
        record = a_record(storage=storage)
        topic = InterviewResume(roots).next_topic(record)
        assert topic is not None
        assert topic.id == "TT-01"

    def test_the_storage_topics_are_the_only_ones_left_while_the_gate_waits_so_none_is_next(
        self, roots: ScopeRoots
    ) -> None:
        record = with_state(a_record(storage=TopicState.PENDING), "TT-01", TopicState.ANSWERED)
        assert InterviewResume(roots).next_topic(record) is None

    @pytest.mark.parametrize("gate", [[COMPLETE], [NOW]])
    def test_the_next_topic_returns_the_storage_topics_once_the_gate_is_confirmed_or_lifted(
        self, roots: ScopeRoots, gate: List[str]
    ) -> None:
        record = with_state(a_record(storage=TopicState.PENDING, gate=gate), "TT-01", TopicState.ANSWERED)
        topic = InterviewResume(roots).next_topic(record)
        assert topic is not None
        assert topic.id == "TT-34"

    @pytest.mark.parametrize(("personas", "entities"), [(None, TopicState.ANSWERED), (TopicState.ANSWERED, None)])
    def test_a_record_without_the_personas_or_the_entities_keeps_todays_order(
        self, roots: ScopeRoots, personas: Optional[TopicState], entities: Optional[TopicState]
    ) -> None:
        record = with_state(a_record(personas=personas, entities=entities), "TT-01", TopicState.ANSWERED)
        topic = InterviewResume(roots).next_topic(record)
        assert topic is not None
        assert topic.id == "TT-34"

    def test_resume_says_what_the_storage_topics_wait_for(self, build: ResumeBuilder, record_path: Path) -> None:
        InterviewRecordFile().write(record_path, a_record(personas=TopicState.PENDING))
        resume, probe = build()
        assert resume.resume() == ExitCode.SUCCESS
        expected = InterviewResume.STORAGE_WAITING.format(missing="FT-06")
        assert expected in probe.output.getvalue()

    def test_resume_names_every_missing_part_joined_by_commas(self, build: ResumeBuilder, record_path: Path) -> None:
        record = a_record(personas=TopicState.PENDING, entities=TopicState.PENDING)
        InterviewRecordFile().write(record_path, record)
        resume, probe = build()
        resume.resume()
        assert InterviewResume.STORAGE_WAITING.format(missing="FT-06, FT-11") in probe.output.getvalue()

    def test_resume_names_the_confirmation_when_both_topics_are_answered(
        self, build: ResumeBuilder, record_path: Path
    ) -> None:
        InterviewRecordFile().write(record_path, a_record())
        resume, probe = build()
        resume.resume()
        assert InterviewResume.STORAGE_WAITING.format(missing="confirmation") in probe.output.getvalue()

    @pytest.mark.parametrize(
        "record",
        [
            a_record(gate=[COMPLETE]),
            a_record(gate=[NOW]),
            a_record(personas=None),
            a_record(storage=TopicState.ANSWERED, personas=TopicState.PENDING),
        ],
    )
    def test_resume_says_nothing_of_storage_when_the_gate_does_not_hold_an_unsettled_topic(
        self, build: ResumeBuilder, record_path: Path, record: InterviewRecord
    ) -> None:
        InterviewRecordFile().write(record_path, record)
        resume, probe = build()
        resume.resume()
        assert "The storage topics wait" not in probe.output.getvalue()
