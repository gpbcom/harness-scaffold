from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Union

import pytest

from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import (
    ClarificationAnswer,
    ClarificationCheck,
    ClarificationMode,
)
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.clarification.record.record import ClarificationRecord


class TestClarificationRecord:
    SECRET: ClassVar[str] = "TOPSECRETCONTENT"
    ANSWERED_AT: ClassVar[datetime] = datetime(2026, 12, 11, 10, 4, tzinfo=UTC)

    def _question(
        self,
        number: int,
        answer: Optional[Union[int, ClarificationAnswer]] = None,
        applied: bool = False,
        mode: ClarificationMode = ClarificationMode.ASKED,
        second_edit: bool = True,
    ) -> ClarificationQuestion:
        edit = ClarificationEdit(page="a/page.md", line=number, before="quickly", after="within 5 seconds")
        question = ClarificationQuestion(
            check=ClarificationCheck.WORDING,
            page=f"a/page-{number}.md",
            line=number,
            finding='"quickly" is on the vague-word list.',
            options=[
                ClarificationOption(label="Within 5 seconds", edit=edit),
                ClarificationOption(label="Keep it", reason="Fine as it is.", edit=edit if second_edit else None),
            ],
            id=f"Q-{number:03d}",
            mode=mode,
            text_digest="sha256:" + "a" * 63 + str(number % 10),
        )
        if answer is None:
            return question
        return question.answered(answer, self.ANSWERED_AT, applied=applied)

    def _record_file(self, root: Path, name: str, questions: List[ClarificationQuestion]) -> Path:
        folder = root / ClarificationRecord.FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{name}{ClarificationRecord.SUFFIX}"
        payload = {"questions": [q.model_dump(mode="json", by_alias=True) for q in questions], "run": name}
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_the_record_path_is_in_the_clarifications_folder_under_the_run_name(self, tmp_path: Path) -> None:
        record = ClarificationRecord(tmp_path, run="20261211T100400000000Z")
        assert record.path == tmp_path / ".hscaffold" / "clarifications" / "20261211T100400000000Z.json"

    def test_creating_a_record_writes_nothing(self, tmp_path: Path) -> None:
        ClarificationRecord(tmp_path)
        assert list(tmp_path.iterdir()) == []

    def test_a_run_without_a_name_is_named_after_the_current_utc_time(self, tmp_path: Path) -> None:
        record = ClarificationRecord(tmp_path)
        run = record.path.name[: -len(ClarificationRecord.SUFFIX)]
        assert datetime.strptime(run, ClarificationRecord.RUN_FORMAT).strftime(ClarificationRecord.RUN_FORMAT) == run

    def test_two_records_made_without_a_run_name_have_different_names(self, tmp_path: Path) -> None:
        assert ClarificationRecord(tmp_path).path != ClarificationRecord(tmp_path).path

    def test_write_makes_the_file_with_sorted_keys_and_one_final_line_feed(self, tmp_path: Path) -> None:
        record = ClarificationRecord(tmp_path, run="one")
        record.write([self._question(1), self._question(2)])
        text = record.path.read_text(encoding="utf-8")
        data = json.loads(text)
        assert text.endswith("}\n")
        assert not text.endswith("\n\n")
        assert data["run"] == "one"
        assert [q["id"] for q in data["questions"]] == ["Q-001", "Q-002"]
        assert text == json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def test_write_keeps_the_kebab_case_keys_of_a_question(self, tmp_path: Path) -> None:
        record = ClarificationRecord(tmp_path, run="one")
        record.write([self._question(1, answer=1, applied=True)])
        question = json.loads(record.path.read_text(encoding="utf-8"))["questions"][0]
        assert "text-digest" in question
        assert "answered-at" in question

    def test_a_second_write_of_the_same_run_replaces_the_file(self, tmp_path: Path) -> None:
        record = ClarificationRecord(tmp_path, run="one")
        record.write([self._question(1), self._question(2)])
        record.write([self._question(3)])
        data = json.loads(record.path.read_text(encoding="utf-8"))
        assert [q["id"] for q in data["questions"]] == ["Q-003"]
        assert [p.name for p in record.path.parent.iterdir()] == ["one.json"]

    def test_closed_holds_the_keys_of_the_kept_applied_and_no_edit_answers(self, tmp_path: Path) -> None:
        kept = self._question(1, answer=ClarificationAnswer.KEEP)
        applied = self._question(2, answer=1, applied=True)
        no_edit = self._question(3, answer=2, second_edit=False)
        ClarificationRecord(tmp_path, run="one").write([kept, applied])
        ClarificationRecord(tmp_path, run="two").write([no_edit])
        assert ClarificationRecord(tmp_path, run="three").closed() == {kept.key, applied.key, no_edit.key}

    def test_closed_never_holds_a_skipped_warned_declined_or_unanswered_question(self, tmp_path: Path) -> None:
        questions = [
            self._question(1, answer=ClarificationAnswer.SKIP),
            self._question(2, mode=ClarificationMode.WARNING),
            self._question(3, answer=1, applied=False),
            self._question(4),
        ]
        ClarificationRecord(tmp_path, run="one").write(questions)
        assert ClarificationRecord(tmp_path, run="two").closed() == set()

    def test_a_missing_folder_gives_an_empty_set_and_creates_nothing(self, tmp_path: Path) -> None:
        assert ClarificationRecord(tmp_path).closed() == set()
        assert list(tmp_path.iterdir()) == []

    def _bad_files(self, root: Path) -> Dict[str, str]:
        invalid = self._question(9).model_dump(mode="json", by_alias=True)
        invalid["options"] = [invalid["options"][0]]
        invalid["finding"] = self.SECRET
        return {
            "not-json": "{" + self.SECRET,
            "wrong-shape": json.dumps({"questions": self.SECRET, "run": "x"}),
            "invalid-question": json.dumps({"questions": [invalid], "run": "x"}),
        }

    @pytest.mark.parametrize("name", ["not-json", "wrong-shape", "invalid-question", "not-utf-8"])
    def test_a_record_that_cannot_be_used_is_passed_over_with_a_warning(
        self, name: str, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        kept = self._question(1, answer=ClarificationAnswer.KEEP)
        self._record_file(tmp_path, "good", [kept])
        folder = tmp_path / ClarificationRecord.FOLDER
        path = folder / f"{name}.json"
        if name == "not-utf-8":
            path.write_bytes(b"\xff\xfe\x00" + self.SECRET.encode("utf-8"))
        else:
            path.write_text(self._bad_files(tmp_path)[name], encoding="utf-8")
        with caplog.at_level(logging.DEBUG):
            closed = ClarificationRecord(tmp_path, run="now").closed()
        warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert closed == {kept.key}
        assert len(warnings) == 1
        assert path.name in warnings[0].getMessage()
        assert self.SECRET not in caplog.text

    def test_a_folder_that_cannot_be_made_raises_the_unwritable_exception(self, tmp_path: Path) -> None:
        (tmp_path / ".hscaffold").write_text("a file", encoding="utf-8")
        with pytest.raises(SETextFileUnwritable):
            ClarificationRecord(tmp_path, run="one").write([self._question(1)])
