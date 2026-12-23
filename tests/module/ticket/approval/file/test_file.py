from __future__ import annotations

import json
from pathlib import Path
from typing import ClassVar, List

import pytest

from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.model.module.ticket.approval.record.record import ApprovalRecord
from hscaffold.module.ticket.approval.exception import SEApprovalUnreadable, SEApprovalUnwritable
from hscaffold.module.ticket.approval.file.file import ApprovalFile


class TestApprovalFile:
    HASH_A: ClassVar[str] = "sha256:" + "a" * 64
    HASH_B: ClassVar[str] = "sha256:" + "b" * 64

    @staticmethod
    def a_record(
        kind: ApprovalKind = ApprovalKind.PLAN,
        subject: str = "T6.11",
        subject_hash: str = "sha256:" + "a" * 64,
        person: str = "ada",
    ) -> ApprovalRecord:
        return ApprovalRecord.model_validate(
            {
                "kind": kind.value,
                "subject": subject,
                "person": person,
                "role": "lead",
                "at": "2026-12-22T10:00:00Z",
                "account": "ada-gh",
                "subject-hash": subject_hash,
            }
        )

    def test_the_path_is_approvals_json_in_the_folder(self, tmp_path: Path) -> None:
        assert ApprovalFile(tmp_path).path == tmp_path / "approvals.json"

    def test_a_missing_file_reads_as_no_record(self, tmp_path: Path) -> None:
        assert ApprovalFile(tmp_path).read() == []

    def test_append_creates_the_folder_and_the_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "docs" / "tickets" / "T6.11"
        approvals = ApprovalFile(folder)

        approvals.append(self.a_record())

        assert approvals.path.is_file()
        assert approvals.read() == [self.a_record()]

    def test_two_appends_keep_the_first_record_and_add_the_second_at_the_end(self, tmp_path: Path) -> None:
        approvals = ApprovalFile(tmp_path)
        first = self.a_record(person="ada")
        second = self.a_record(person="grace")

        approvals.append(first)
        approvals.append(second)

        records: List[ApprovalRecord] = approvals.read()
        assert records == [first, second]
        assert records[0] == first

    def test_the_written_json_is_a_list_keyed_by_subject_hash(self, tmp_path: Path) -> None:
        approvals = ApprovalFile(tmp_path)

        approvals.append(self.a_record())

        text = approvals.path.read_text(encoding="utf-8")
        data = json.loads(text)
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["subject-hash"] == self.HASH_A
        assert "subject_hash" not in data[0]
        assert text.endswith("\n")

    def test_covering_filters_on_kind_subject_and_hash(self, tmp_path: Path) -> None:
        approvals = ApprovalFile(tmp_path)
        wanted = self.a_record()
        later = self.a_record(person="grace")
        approvals.append(wanted)
        approvals.append(self.a_record(kind=ApprovalKind.PUSH))
        approvals.append(self.a_record(subject="T6.12"))
        approvals.append(self.a_record(subject_hash=self.HASH_B))
        approvals.append(later)

        assert approvals.covering(ApprovalKind.PLAN, "T6.11", self.HASH_A) == [wanted, later]

    def test_covering_a_missing_file_is_empty(self, tmp_path: Path) -> None:
        assert ApprovalFile(tmp_path).covering(ApprovalKind.PLAN, "T6.11", self.HASH_A) == []

    @pytest.mark.parametrize(
        "content",
        [
            "{not json",
            '{"kind": "plan"}',
            '["not a record"]',
            '[{"kind": "plan"}]',
            '[{"kind": "nope", "subject": "T6.11", "person": "ada", "role": "lead", '
            '"at": "2026-12-22T10:00:00Z", "account": "a", "subject-hash": "bad"}]',
        ],
    )
    def test_an_unreadable_file_is_refused_by_every_operation(self, tmp_path: Path, content: str) -> None:
        approvals = ApprovalFile(tmp_path)
        approvals.path.write_text(content, encoding="utf-8")

        with pytest.raises(SEApprovalUnreadable):
            approvals.read()
        with pytest.raises(SEApprovalUnreadable):
            approvals.covering(ApprovalKind.PLAN, "T6.11", self.HASH_A)
        with pytest.raises(SEApprovalUnreadable):
            approvals.append(self.a_record())

        assert approvals.path.read_text(encoding="utf-8") == content

    def test_a_file_that_is_not_utf8_is_unreadable(self, tmp_path: Path) -> None:
        approvals = ApprovalFile(tmp_path)
        approvals.path.write_bytes(b"\xff\xfe\x00")

        with pytest.raises(SEApprovalUnreadable):
            approvals.read()

    def test_an_invalid_item_is_named_by_its_index(self, tmp_path: Path) -> None:
        approvals = ApprovalFile(tmp_path)
        approvals.append(self.a_record())
        data = json.loads(approvals.path.read_text(encoding="utf-8"))
        data.append({"kind": "plan"})
        approvals.path.write_text(json.dumps(data), encoding="utf-8")

        with pytest.raises(SEApprovalUnreadable) as raised:
            approvals.read()

        assert "approvals.json" in raised.value.cause
        assert "1" in raised.value.cause

    def test_an_unwritable_target_is_refused(self, tmp_path: Path) -> None:
        blocker = tmp_path / "blocker"
        blocker.write_text("a file, not a folder", encoding="utf-8")
        approvals = ApprovalFile(blocker)

        with pytest.raises(SEApprovalUnwritable):
            approvals.append(self.a_record())

    def test_a_target_that_is_a_folder_is_refused(self, tmp_path: Path) -> None:
        approvals = ApprovalFile(tmp_path)
        approvals.path.mkdir()

        with pytest.raises((SEApprovalUnreadable, SEApprovalUnwritable)):
            approvals.append(self.a_record())
