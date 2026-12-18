from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationMode
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from tests.module.spec.clarification.clarification.helpers import ClarificationProject


class TestApply:
    def _changed(self, project: ClarificationProject, after: str) -> List[str]:
        lines = list(project.lines)
        lines[2] = after
        return lines

    def test_the_edit_is_shown_before_the_confirmation_and_written_only_on_y(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        (question,) = project.asked(project.finding())
        out = project.out.getvalue()
        assert out.index("Proposed edit, a.md, line 3:") < out.index(project.AFTER) < out.index("Write this edit?")
        assert project.page_lines() == self._changed(project, project.AFTER)
        assert str(question.answer) == "1"
        assert question.applied is True
        assert question.is_closed

    def test_the_other_lines_of_the_page_are_left_as_they_were(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n1\ny\n")
        project.asked(project.finding(), project.second())
        assert project.page_lines() == [
            "# Board",
            "",
            project.AFTER,
            "It lists the cards and the lanes.",
        ]

    @pytest.mark.parametrize(
        ("answers", "interrupt_after"),
        [("1\nn\n", None), ("1\n\n", None), ("1\ny\n", 1), ("1\n", None)],
        ids=["n", "enter", "ctrl-c", "closed terminal"],
    )
    def test_nothing_is_written_to_the_page_unless_the_edit_is_confirmed(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, answers: str, interrupt_after: Optional[int]
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers=answers)
        if interrupt_after is not None:
            project.interrupt_after(interrupt_after)
        (question,) = project.asked(project.finding())
        assert project.page_lines() == project.lines
        assert question.applied is False

    @pytest.mark.parametrize("answers", ["1\nn\nk\n", "1\n\nk\n"], ids=["n", "enter"])
    def test_a_declined_edit_answers_the_number_and_goes_on_to_the_next_question(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, answers: str
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers=answers)
        first, second = project.asked(project.finding(), project.second())
        assert str(first.answer) == "1"
        assert first.applied is False
        assert second.answer == ClarificationAnswer.KEEP

    def test_ctrl_c_at_the_confirmation_answers_the_number_without_applying_it(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        project.interrupt_after(1)
        first, second = project.asked(project.finding(), project.second())
        assert str(first.answer) == "1"
        assert first.applied is False
        assert second.answer is None

    def test_a_closed_terminal_at_the_confirmation_leaves_the_question_unanswered(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\n")
        (question,) = project.asked(project.finding())
        assert question.answer is None
        assert question.mode is ClarificationMode.WARNING
        assert not question.is_closed

    def test_a_free_answer_becomes_the_new_text_of_the_line_after_the_same_confirmation(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        typed = "The board SHALL answer in 2 seconds."
        project = ClarificationProject(monkeypatch, tmp_path, answers=f"3\n{typed}\ny\n")
        (question,) = project.asked(project.finding())
        out = project.out.getvalue()
        assert out.index("The new text of the line") < out.index("Proposed edit, a.md, line 3:")
        assert out.index(typed) < out.index("Write this edit?")
        assert project.page_lines() == self._changed(project, typed)
        assert str(question.answer) == "3"
        assert question.applied is True

    def test_a_free_answer_is_not_written_unless_it_is_confirmed(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="3\nSomething new.\nn\n")
        (question,) = project.asked(project.finding())
        assert project.page_lines() == project.lines
        assert str(question.answer) == "3"
        assert question.applied is False

    def test_a_free_answer_equal_to_the_line_writes_nothing_and_applies_nothing(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="3\nThe board should update quickly.\n")
        (question,) = project.asked(project.finding())
        assert project.page_lines() == project.lines
        assert str(question.answer) == "3"
        assert question.applied is False
        assert "Write this edit?" not in project.out.getvalue()

    def test_an_edit_that_cannot_be_applied_leaves_the_page_and_the_question_open(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        (question,) = project.asked(project.finding(before="Not what the line says."))
        out = project.out.getvalue()
        assert project.page_lines() == project.lines
        assert question.answer is None
        assert not question.is_closed
        assert "WARN  The edit was not written: " in out
        assert "The question stays open." in out

    def test_a_record_that_cannot_be_written_prints_a_notice_and_raises_nothing(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        (tmp_path / ".hscaffold").write_text("in the way", encoding="utf-8")
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        (question,) = project.asked(project.finding())
        out = project.out.getvalue()
        assert out.count("WARN  The answers were not recorded: ") == 1
        assert project.page_lines() == self._changed(project, project.AFTER)
        assert str(question.answer) == "1"

    def test_the_record_holds_the_applied_question_as_closed(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        (question,) = project.asked(project.finding())
        record = ClarificationRecord(tmp_path)
        assert record.path.is_relative_to(tmp_path / ".hscaffold" / "clarifications")
        assert record.closed() == {question.key}

    def test_the_record_is_not_written_when_nothing_was_answered(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="")
        project.asked(project.finding())
        assert not (tmp_path / ".hscaffold").exists()
