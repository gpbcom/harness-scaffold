from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationMode
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from tests.module.spec.clarification.clarification.helpers import ClarificationProject


class TestAsk:
    def test_one_question_is_asked_at_a_time(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="2\n2\n")
        questions = project.asked(project.finding(), project.second())
        out = project.out.getvalue()
        assert [str(question.answer) for question in questions] == ["2", "2"]
        assert out.index("Question 1 of 2") < out.index("Your choice") < out.index("Question 2 of 2")
        assert out.count("Your choice") == 2

    def test_enter_takes_the_first_option(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="\n\n")
        (question,) = project.asked(project.finding())
        assert str(question.answer) == "1"
        assert question.answered_at is not None
        assert question.applied is False
        assert project.page_lines() == project.lines

    def test_s_skips_the_question_which_stays_open(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="s\n")
        (question,) = project.asked(project.finding())
        assert question.answer == ClarificationAnswer.SKIP
        assert not question.is_closed
        assert project.page_lines() == project.lines

    def test_k_keeps_the_text_and_closes_the_question(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="k\n")
        (question,) = project.asked(project.finding())
        assert question.answer == ClarificationAnswer.KEEP
        assert question.is_closed
        assert question.applied is False
        assert project.page_lines() == project.lines
        assert question.key in ClarificationRecord(tmp_path).closed()

    def test_an_option_with_neither_an_edit_nor_free_text_is_the_answer_and_closes_the_question(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="2\n")
        (question,) = project.asked(project.finding())
        assert str(question.answer) == "2"
        assert question.is_closed
        assert project.page_lines() == project.lines
        assert "Write this edit?" not in project.out.getvalue()

    def test_an_answer_that_is_not_offered_is_asked_again(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="9\nx\n2\n")
        (question,) = project.asked(project.finding())
        assert str(question.answer) == "2"
        assert project.out.getvalue().count("is not offered") == 2

    def test_the_summary_follows_the_questions_and_gives_the_code_it_was_given(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="k\n")
        flow, questions = project.raised(project.finding())
        flow.settle(questions, 3, ExitCode.FAILURE)
        assert "Exit code 1." in project.out.getvalue()
        assert "1 question: 1 kept. Result FAIL." in project.out.getvalue()

    def test_with_no_terminal_only_warnings_print_and_nothing_is_asked_or_written(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n", interactive=False)
        before = project.files()
        (question,) = project.asked(project.finding())
        out = project.out.getvalue()
        assert "WARN  wording  a.md:3  The word quickly is vague." in out
        assert "Nothing was changed." in out
        assert "Your choice" not in out
        assert question.mode is ClarificationMode.WARNING
        assert question.answer is None
        assert project.keys.tell() == 0
        assert project.files() == before
        assert not (tmp_path / ".hscaffold").exists()

    def test_an_output_that_is_no_terminal_asks_nothing(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n", out_tty=False)
        before = project.files()
        (question,) = project.asked(project.finding())
        assert "WARN  wording  a.md:3" in project.out.getvalue()
        assert "Your choice" not in project.out.getvalue()
        assert question.mode is ClarificationMode.WARNING
        assert project.keys.tell() == 0
        assert project.files() == before

    def test_it_can_ask_only_with_a_terminal_for_input_and_for_output(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        assert ClarificationProject(monkeypatch, tmp_path / "a").clarification().can_ask() is True
        assert ClarificationProject(monkeypatch, tmp_path / "b", interactive=False).clarification().can_ask() is False
        assert ClarificationProject(monkeypatch, tmp_path / "c", out_tty=False).clarification().can_ask() is False
        closed = ClarificationProject(monkeypatch, tmp_path / "d")
        monkeypatch.delattr(closed.out, "isatty")
        closed.out.close()
        assert closed.clarification().can_ask() is False

    def test_the_terminal_closing_turns_the_unanswered_into_warnings_and_keeps_the_answers_given(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="k\n")
        first, second = project.asked(project.finding(), project.second())
        assert first.answer == ClarificationAnswer.KEEP
        assert first.is_closed
        assert second.answer is None
        assert second.mode is ClarificationMode.WARNING
        assert "WARN  wording  a.md:4  The cards are not defined." in project.out.getvalue()
        assert first.key in ClarificationRecord(tmp_path).closed()
        assert second.key not in ClarificationRecord(tmp_path).closed()
        assert project.page_lines() == project.lines

    def test_ctrl_c_at_the_choice_turns_the_unanswered_into_warnings_and_keeps_the_answers_given(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="k\nk\nk\n")
        project.interrupt_after(1)
        first, second = project.asked(project.finding(), project.second())
        assert first.answer == ClarificationAnswer.KEEP
        assert second.answer is None
        assert second.mode is ClarificationMode.WARNING
        assert "WARN  wording  a.md:4  The cards are not defined." in project.out.getvalue()
        assert first.key in ClarificationRecord(tmp_path).closed()
        assert second.key not in ClarificationRecord(tmp_path).closed()

    def test_ctrl_c_at_the_first_choice_answers_nothing_and_writes_nothing(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="k\n")
        project.interrupt_after(0)
        before = project.files()
        (question,) = project.asked(project.finding())
        assert question.answer is None
        assert question.mode is ClarificationMode.WARNING
        assert project.files() == before
