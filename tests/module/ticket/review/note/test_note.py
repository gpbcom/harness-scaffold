from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.review.note.note import ReviewNoteFile


def a_record(texts: List[str]) -> ReviewRecord:
    return ReviewRecord(
        ticket="T5.09",
        mode=ReviewMode.CONFIRM,
        rounds=2,
        follow_ups=[ReviewFinding(severity=FindingSeverity.FOLLOW_UP, text=text) for text in texts],
    )


class TestReviewNoteFile:
    def test_the_path_is_review_md_in_the_folder(self, tmp_path: Path) -> None:
        assert ReviewNoteFile(tmp_path).path == tmp_path / "REVIEW.md"

    def test_write_names_the_ticket_the_mode_and_the_rounds(self, tmp_path: Path) -> None:
        note = ReviewNoteFile(tmp_path)
        note.write(a_record([]))
        text = note.path.read_text(encoding="utf-8")
        assert "T5.09" in text
        assert "confirm" in text
        assert "2" in text

    def test_write_lists_each_follow_up_text(self, tmp_path: Path) -> None:
        note = ReviewNoteFile(tmp_path)
        note.write(a_record(["Rename the helper.", "Document the flag."]))
        text = note.path.read_text(encoding="utf-8")
        assert "Rename the helper." in text
        assert "Document the flag." in text
        assert ReviewNoteFile.NONE not in text

    def test_write_says_none_when_there_is_no_follow_up(self, tmp_path: Path) -> None:
        note = ReviewNoteFile(tmp_path)
        note.write(a_record([]))
        assert "None." in note.path.read_text(encoding="utf-8")

    @pytest.mark.parametrize("texts", [[], ["One."], ["One.", "Two."]])
    def test_no_placeholder_of_the_template_is_left(self, tmp_path: Path, texts: List[str]) -> None:
        note = ReviewNoteFile(tmp_path)
        assert "{{" not in note.render(a_record(texts))
        note.write(a_record(texts))
        assert "{{" not in note.path.read_text(encoding="utf-8")
