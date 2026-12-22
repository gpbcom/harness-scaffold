from __future__ import annotations

# Standard library imports
from datetime import date
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.generation.exception import SESpecGenerationRecordRefused
from hscaffold.module.spec.generation.source.source import GenerationSource

DAY = date(2026, 12, 3)


def a_record(status: RecordStatus) -> InterviewRecord:
    topics: List[InterviewTopic] = [
        InterviewTopic(
            id="FT-01",
            title="Product vision",
            part=InterviewPart.FUNCTIONAL,
            state=TopicState.ANSWERED,
            answers=[
                InterviewAnswer(
                    id="FT-01.1",
                    question="What does the product do?",
                    answer="Invoices.",
                    option="free",
                    state=AnswerState.ANSWERED,
                    given_by="Ana",
                    on=DAY,
                )
            ],
        )
    ]
    confirmed = status == RecordStatus.CONFIRMED
    return InterviewRecord(
        project_name="acme-api",
        status=status,
        catalogue_version="1",
        started=DAY,
        ai_tool="claude-code",
        topics=topics,
        confirmed_by="Ana" if confirmed else None,
        confirmed_on=DAY if confirmed else None,
    )


class TestGenerationSource:
    def test_a_confirmed_record_is_read(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        record = a_record(RecordStatus.CONFIRMED)
        InterviewRecordFile().write(path, record)
        assert GenerationSource().read(path) == record

    def test_the_record_file_is_left_unchanged_by_the_read(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        InterviewRecordFile().write(path, a_record(RecordStatus.CONFIRMED))
        before = path.read_bytes()
        mtime = path.stat().st_mtime_ns
        GenerationSource().read(path)
        assert path.read_bytes() == before
        assert path.stat().st_mtime_ns == mtime

    @pytest.mark.parametrize("status", [RecordStatus.DRAFT, RecordStatus.IN_REVIEW])
    def test_an_unconfirmed_record_is_refused_with_its_status_and_the_confirmation_step(
        self, tmp_path: Path, status: RecordStatus
    ) -> None:
        path = tmp_path / "INTERVIEW.md"
        InterviewRecordFile().write(path, a_record(status))
        with pytest.raises(SESpecGenerationRecordRefused) as caught:
            GenerationSource().read(path)
        assert str(path) in caught.value.cause
        assert status.value in caught.value.cause
        assert "confirm" in caught.value.action
        assert caught.value.exit_code is ExitCode.USAGE

    def test_an_unconfirmed_record_file_is_left_unchanged(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        InterviewRecordFile().write(path, a_record(RecordStatus.IN_REVIEW))
        before = path.read_bytes()
        with pytest.raises(SESpecGenerationRecordRefused):
            GenerationSource().read(path)
        assert path.read_bytes() == before

    def test_a_missing_record_is_refused_and_names_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        with pytest.raises(SESpecGenerationRecordRefused) as caught:
            GenerationSource().read(path)
        assert str(path) in caught.value.cause
        assert caught.value.exit_code is ExitCode.USAGE
        assert not path.exists()

    def test_a_conflicted_record_is_refused_and_names_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        path.write_text("<<<<<<< HEAD\nnot a record\n", encoding="utf-8")
        with pytest.raises(SESpecGenerationRecordRefused) as caught:
            GenerationSource().read(path)
        assert str(path) in caught.value.cause

    def test_an_unparsable_record_is_refused_and_names_the_file(self, tmp_path: Path) -> None:
        path = tmp_path / "INTERVIEW.md"
        path.write_text("# Interview record: acme-api\n\nNothing else.\n", encoding="utf-8")
        with pytest.raises(SESpecGenerationRecordRefused) as caught:
            GenerationSource().read(path)
        assert str(path) in caught.value.cause
