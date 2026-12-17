from __future__ import annotations

# Standard library imports
from datetime import date
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import (
    SEInterviewRecordConflicted,
    SEInterviewRecordMissing,
    SEInterviewRecordUnparsable,
    SEInterviewRecordUnwritable,
)
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)


def full_record() -> InterviewRecord:
    return InterviewRecord(
        project_name="acme-api",
        catalogue_version="1",
        started=DAY,
        ai_tool="claude-code",
        topics=[
            InterviewTopic(
                id="FT-01",
                title="Product vision",
                part=InterviewPart.FUNCTIONAL,
                state=TopicState.ANSWERED,
                answers=[
                    InterviewAnswer(
                        id="FT-01.1",
                        question="What does the product do?",
                        answer="Invoices | quotes, with café",
                        option="free",
                        state=AnswerState.ANSWERED,
                        given_by="Ana",
                        on=DAY,
                    )
                ],
            ),
            InterviewTopic(
                id="TT-01",
                title="Languages",
                part=InterviewPart.TECHNICAL,
                state=TopicState.ANSWERED,
                answers=[
                    InterviewAnswer(
                        id="TT-01.1",
                        question="Which languages will the project use?",
                        answer="Python",
                        option="python",
                        state=AnswerState.ANSWERED,
                        given_by="Ana",
                        on=DAY,
                        harness_key="languages",
                    )
                ],
            ),
            InterviewTopic(
                id="TT-02",
                title="Git host",
                part=InterviewPart.TECHNICAL,
                state=TopicState.IN_PROGRESS,
                answers=[
                    InterviewAnswer(
                        id="TT-02.1",
                        question="Which Git host will the project use?",
                        answer="GitHub",
                        state=AnswerState.PROPOSED,
                        proposed_by="scan",
                        source=".git/config",
                        on=DAY,
                        harness_key="git.host",
                    )
                ],
            ),
            InterviewTopic(
                id="TT-03",
                title="Hosting",
                part=InterviewPart.TECHNICAL,
                state=TopicState.OPEN,
                reason="Waiting for the budget.",
                answers=[
                    InterviewAnswer(
                        id="TT-03.1",
                        question="Where will it run?",
                        state=AnswerState.OPEN,
                        reason="Waiting for the budget.",
                        given_by="Ana",
                        on=DAY,
                    )
                ],
            ),
            InterviewTopic(
                id="TT-04",
                title="Mobile",
                part=InterviewPart.TECHNICAL,
                state=TopicState.NOT_APPLICABLE,
                reason="No mobile app.",
            ),
        ],
    )


def empty_record() -> InterviewRecord:
    return InterviewRecord(project_name="acme-api", catalogue_version="1", started=DAY, ai_tool="claude-code")


def section(text: str, heading: str) -> str:
    parts = text.split(f"\n## {heading}\n", 1)
    assert len(parts) == 2, heading
    return parts[1].split("\n## ", 1)[0]


def recorded() -> InterviewRecord:
    source = SampleQuestionSource()
    recorder = AnswerRecorder()
    record = recorder.begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())
    record = recorder.type_answer(record, source.questions("FT-01")[0], "A tool for invoices.", "Ana", DAY)
    record = recorder.choose(record, source.questions("TT-01")[0], "python", "Ana", DAY)
    return recorder.leave_open(record, source.questions("TT-02")[0], "Not decided.", "Ana", DAY)


def with_history(record: InterviewRecord) -> InterviewRecord:
    topics = list(record.topics)
    first = topics[0].answers[0]
    earlier = first.model_copy(update={"answer": "An older text."})
    topics[0] = topics[0].model_copy(update={"answers": [first.model_copy(update={"history": [earlier]})]})
    return record.model_copy(update={"topics": topics})


def confirmed(record: InterviewRecord) -> InterviewRecord:
    data = record.model_dump(by_alias=True)
    data.update({"status": "confirmed", "confirmed-by": "Ana", "confirmed-on": DAY})
    return InterviewRecord.model_validate(data)


def block_lines(text: str) -> int:
    return text.split("\n").index("```yaml") + 1


class TestInterviewRecordFile:
    def test_the_text_holds_the_header_lines(self) -> None:
        lines = InterviewRecordFile().to_text(full_record()).split("\n")
        assert lines[0] == "# Interview record: acme-api"
        assert lines[1] == ""
        assert lines[2:6] == [
            "- status: draft",
            "- catalogue-version: 1",
            "- started: 2026-12-03",
            "- ai-tool: claude-code",
        ]

    def test_the_text_has_one_section_per_topic_in_record_order(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        headings = [line for line in text.split("\n") if line.startswith("## ")]
        assert headings[:5] == [
            "## FT-01 Product vision",
            "## TT-01 Languages",
            "## TT-02 Git host",
            "## TT-03 Hosting",
            "## TT-04 Mobile",
        ]
        assert headings[5:] == [
            "## Decisions",
            "## Proposals to confirm",
            "## Open topics",
            "## Not applicable",
            "## Next step",
            "## Machine-readable record",
        ]

    def test_a_topic_section_shows_its_state_its_reason_and_its_answer_table(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        body = section(text, "TT-01 Languages")
        assert "- state: answered" in body
        assert "- reason:" not in body
        assert "| Question | Answer | State | Given by | On | Key |" in body
        assert "| --- | --- | --- | --- | --- | --- |" in body
        assert (
            "| TT-01.1 Which languages will the project use? | Python | answered | Ana | 2026-12-03 | `languages` |"
            in body
        )
        assert "- reason: Waiting for the budget." in section(text, "TT-03 Hosting")

    def test_a_topic_without_answers_has_no_table(self) -> None:
        body = section(InterviewRecordFile().to_text(full_record()), "TT-04 Mobile")
        assert "- state: not-applicable" in body
        assert "- reason: No mobile app." in body
        assert "| Question |" not in body

    def test_a_pipe_inside_a_cell_is_escaped(self) -> None:
        body = section(InterviewRecordFile().to_text(full_record()), "FT-01 Product vision")
        assert "Invoices \\| quotes, with café" in body

    def test_a_proposal_is_written_proposed_in_its_table_and_never_under_decisions(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        body = section(text, "TT-02 Git host")
        assert (
            "| TT-02.1 Which Git host will the project use? | GitHub (Proposed) | proposed | scan: .git/config "
            "| 2026-12-03 | `git.host` |" in body
        )
        decisions = section(text, "Decisions")
        assert "TT-02" not in decisions
        assert "(Proposed)" not in decisions

    def test_the_decisions_table_has_one_row_per_answered_topic(self) -> None:
        decisions = section(InterviewRecordFile().to_text(full_record()), "Decisions")
        assert "| Topic | Decision |" in decisions
        assert "| FT-01 Product vision | Invoices \\| quotes, with café |" in decisions
        assert "| TT-01 Languages | Python |" in decisions

    def test_the_proposals_are_bullets_with_their_source(self) -> None:
        proposals = section(InterviewRecordFile().to_text(full_record()), "Proposals to confirm")
        assert "- TT-02.1 Which Git host will the project use?: GitHub (Proposed, from .git/config)" in proposals

    def test_a_proposal_without_source_names_who_proposed_it(self) -> None:
        record = full_record()
        topics = list(record.topics)
        answer = topics[2].answers[0].model_copy(update={"source": None, "proposed_by": "agent"})
        topics[2] = topics[2].model_copy(update={"answers": [answer]})
        text = InterviewRecordFile().to_text(record.model_copy(update={"topics": topics}))
        assert "GitHub (Proposed, from agent)" in section(text, "Proposals to confirm")
        assert "| agent |" in section(text, "TT-02 Git host")

    def test_the_open_and_not_applicable_tables_hold_their_reason(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        open_topics = section(text, "Open topics")
        assert "| Topic | Reason |" in open_topics
        assert "| TT-03 Hosting | Waiting for the budget. |" in open_topics
        not_applicable = section(text, "Not applicable")
        assert "| Topic | Reason |" in not_applicable
        assert "| TT-04 Mobile | No mobile app. |" in not_applicable

    def test_an_open_answer_shows_its_reason_in_the_answer_cell(self) -> None:
        body = section(InterviewRecordFile().to_text(full_record()), "TT-03 Hosting")
        row = next(line for line in body.split("\n") if line.startswith("| TT-03.1"))
        assert "Waiting for the budget." in row
        assert "| open |" in row

    @pytest.mark.parametrize("heading", ["Decisions", "Proposals to confirm", "Open topics", "Not applicable"])
    def test_an_empty_section_reads_none(self, heading: str) -> None:
        assert section(InterviewRecordFile().to_text(empty_record()), heading).strip() == "None"

    def test_the_next_step_is_written(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        assert section(text, "Next step").strip() == InterviewRecordFile.NEXT_STEP

    def test_the_machine_readable_block_loads_back_to_the_record(self) -> None:
        record = full_record()
        text = InterviewRecordFile().to_text(record)
        block = section(text, "Machine-readable record")
        assert block.strip().startswith("```yaml")
        assert block.strip().endswith("```")
        body = block.strip()[len("```yaml") : -len("```")]
        loaded = yaml.safe_load(body)[InterviewRecordFile.BLOCK_NAME]
        assert InterviewRecord.model_validate(loaded) == record

    def test_the_text_ends_with_one_newline_and_has_no_carriage_return(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        assert text.endswith("```\n")
        assert not text.endswith("\n\n")
        assert "\r" not in text

    def test_write_creates_docs_and_writes_utf_8_with_unix_line_endings(self, tmp_path: Path) -> None:
        path = tmp_path / InterviewRecordFile.RECORD_PATH
        InterviewRecordFile().write(path, full_record())
        data = path.read_bytes()
        assert b"\r" not in data
        assert data.decode("utf-8") == InterviewRecordFile().to_text(full_record())
        assert "café".encode() in data

    def test_a_second_write_of_the_same_record_leaves_identical_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "docs" / "INTERVIEW.md"
        InterviewRecordFile().write(path, full_record())
        first = path.read_bytes()
        InterviewRecordFile().write(path, full_record())
        assert path.read_bytes() == first

    def test_write_leaves_no_temporary_file_beside_the_record(self, tmp_path: Path) -> None:
        path = tmp_path / "docs" / "INTERVIEW.md"
        InterviewRecordFile().write(path, full_record())
        names: List[str] = [entry.name for entry in path.parent.iterdir()]
        assert names == ["INTERVIEW.md"]

    def test_an_unwritable_path_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "docs").write_text("a file where the folder should be", encoding="utf-8")
        with pytest.raises(SEInterviewRecordUnwritable):
            InterviewRecordFile().write(tmp_path / "docs" / "INTERVIEW.md", full_record())

    def test_a_confirmed_record_shows_who_confirmed_it_and_when_in_its_header(self) -> None:
        lines = InterviewRecordFile().to_text(confirmed(recorded())).split("\n")
        assert lines[2:8] == [
            "- status: confirmed",
            "- catalogue-version: 1",
            "- started: 2026-12-03",
            "- ai-tool: claude-code",
            "- confirmed-by: Ana",
            "- confirmed-on: 2026-12-03",
        ]

    def test_a_confirmed_record_has_the_confirmed_next_step(self) -> None:
        text = InterviewRecordFile().to_text(confirmed(recorded()))
        assert section(text, "Next step").strip() == InterviewRecordFile.CONFIRMED_NEXT_STEP

    def test_a_draft_record_has_no_confirmation_line_and_the_usual_next_step(self) -> None:
        text = InterviewRecordFile().to_text(full_record())
        assert "confirmed-by" not in text.split("## ", 1)[0]
        assert "confirmed-on" not in text.split("## ", 1)[0]
        assert section(text, "Next step").strip() == InterviewRecordFile.NEXT_STEP

    def test_an_answer_with_no_history_has_no_history_key_in_the_block(self) -> None:
        block = section(InterviewRecordFile().to_text(full_record()), "Machine-readable record")
        assert "history" not in block

    def test_an_answer_with_a_history_keeps_it_in_the_block(self) -> None:
        block = section(InterviewRecordFile().to_text(with_history(recorded())), "Machine-readable record")
        assert "history:" in block
        assert "An older text." in block

    @pytest.mark.parametrize(
        "make", [full_record, recorded, lambda: with_history(recorded()), lambda: confirmed(recorded())]
    )
    def test_read_returns_the_record_that_was_written(
        self, tmp_path: Path, make: Callable[[], InterviewRecord]
    ) -> None:
        path = tmp_path / "docs" / "INTERVIEW.md"
        record = make()
        InterviewRecordFile().write(path, record)
        assert InterviewRecordFile().read(path) == record

    def test_read_never_changes_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "docs" / "INTERVIEW.md"
        InterviewRecordFile().write(path, confirmed(recorded()))
        before = path.read_bytes()
        InterviewRecordFile().read(path)
        assert path.read_bytes() == before
        assert [entry.name for entry in path.parent.iterdir()] == ["INTERVIEW.md"]

    def test_read_of_a_missing_file_is_refused_and_points_to_the_interview(self, tmp_path: Path) -> None:
        with pytest.raises(SEInterviewRecordMissing) as caught:
            InterviewRecordFile().read(tmp_path / "docs" / "INTERVIEW.md")
        assert "hscaffold interview" in caught.value.action

    @pytest.mark.parametrize("marker", ["<<<<<<< HEAD", "=======", ">>>>>>> feature/other"])
    def test_read_of_a_file_with_conflict_markers_names_the_line(self, tmp_path: Path, marker: str) -> None:
        path = tmp_path / "INTERVIEW.md"
        text = InterviewRecordFile().to_text(recorded())
        lines = text.split("\n")
        lines.insert(4, marker)
        path.write_text("\n".join(lines), encoding="utf-8")
        with pytest.raises(SEInterviewRecordConflicted) as caught:
            InterviewRecordFile().read(path)
        assert str(path) in caught.value.cause
        assert "5" in caught.value.cause

    def test_the_conflict_check_comes_before_the_parsing(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        path.write_text("<<<<<<< HEAD\nnot a record\n", encoding="utf-8")
        with pytest.raises(SEInterviewRecordConflicted):
            InterviewRecordFile().read(path)

    def test_a_line_that_only_starts_like_a_marker_is_no_conflict(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        record = recorded()
        InterviewRecordFile().write(path, record)
        text = path.read_text(encoding="utf-8").replace("## Next step", "## Next step\n\n======== not a marker", 1)
        path.write_text(text, encoding="utf-8")
        assert InterviewRecordFile().read(path) == record

    def test_a_file_with_no_machine_readable_block_is_unparsable(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        path.write_text("# Interview record: acme-api\n\nNothing else.\n", encoding="utf-8")
        with pytest.raises(SEInterviewRecordUnparsable) as caught:
            InterviewRecordFile().read(path)
        assert str(path) in caught.value.cause

    def test_a_block_without_the_record_key_is_unparsable(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        path.write_text("# Title\n\n```yaml\nother-key:\n  a: 1\n```\n", encoding="utf-8")
        with pytest.raises(SEInterviewRecordUnparsable):
            InterviewRecordFile().read(path)

    def test_a_file_that_is_not_utf_8_is_unparsable(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        path.write_bytes(b"\xff\xfe\x00 not text")
        with pytest.raises(SEInterviewRecordUnparsable) as caught:
            InterviewRecordFile().read(path)
        assert str(path) in caught.value.cause

    def test_broken_yaml_is_unparsable_and_names_the_file_and_a_line(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        text = InterviewRecordFile().to_text(recorded())
        start = block_lines(text)
        broken = text.replace("```yaml\n", "```yaml\ninterview-record: [unclosed\n  key: : :\n", 1)
        path.write_text(broken, encoding="utf-8")
        with pytest.raises(SEInterviewRecordUnparsable) as caught:
            InterviewRecordFile().read(path)
        assert str(path) in caught.value.cause
        assert any(str(number) in caught.value.cause for number in range(start, start + 4))

    @pytest.mark.parametrize(
        ("old", "new"), [("status: draft", "status: finished"), ("project-name: acme-api", "project-name: ''")]
    )
    def test_data_the_model_refuses_is_unparsable(self, tmp_path: Path, old: str, new: str) -> None:
        path = tmp_path / "INTERVIEW.md"
        text = InterviewRecordFile().to_text(recorded())
        block_start = text.index("```yaml")
        assert old in text[block_start:]
        path.write_text(text[:block_start] + text[block_start:].replace(old, new, 1), encoding="utf-8")
        with pytest.raises(SEInterviewRecordUnparsable) as caught:
            InterviewRecordFile().read(path)
        assert str(path) in caught.value.cause
        assert str(block_lines(text)) in caught.value.cause
