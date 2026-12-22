from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.review.record.record import ReviewRecordFile


def a_record() -> ReviewRecord:
    return ReviewRecord(
        ticket="T5.09",
        mode=ReviewMode.FULL,
        rounds=1,
        blocking=[ReviewFinding(severity=FindingSeverity.BLOCKING, file="src/app.py", line=3, text="A bug.")],
        follow_ups=[ReviewFinding(severity=FindingSeverity.FOLLOW_UP, text="A later idea.")],
    )


class TestReviewRecordFile:
    def test_the_path_is_the_findings_file_of_the_evidence_folder(self, tmp_path: Path) -> None:
        file = ReviewRecordFile(tmp_path)
        assert file.path == tmp_path / "tests-evidences" / "review-findings.json"

    def test_a_missing_file_reads_as_none_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            assert ReviewRecordFile(tmp_path).read() is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    @pytest.mark.parametrize(
        "content",
        ["not json at all", "[1, 2]", '{"ticket": "bad", "mode": "full"}', '{"ticket": "T5.09", "mode": "other"}'],
    )
    def test_an_unparsable_or_refused_file_reads_as_none_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, content: str
    ) -> None:
        file = ReviewRecordFile(tmp_path)
        file.path.parent.mkdir(parents=True)
        file.path.write_text(content, encoding="utf-8")
        with caplog.at_level(logging.WARNING):
            assert file.read() is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_written_record_reads_back_the_same(self, tmp_path: Path) -> None:
        file = ReviewRecordFile(tmp_path)
        record = a_record()
        file.write(record)
        read = file.read()
        assert read == record
        assert read is not None
        assert len(read.blocking) == 1
        assert len(read.follow_ups) == 1

    def test_write_creates_the_folder_and_uses_kebab_case_keys(self, tmp_path: Path) -> None:
        file = ReviewRecordFile(tmp_path)
        file.write(a_record())
        text = file.path.read_text(encoding="utf-8")
        data = json.loads(text)
        assert "follow-ups" in data
        assert "follow_ups" not in data
        assert data["ticket"] == "T5.09"
        assert text.endswith("\n")
        assert text.startswith('{\n  "')
