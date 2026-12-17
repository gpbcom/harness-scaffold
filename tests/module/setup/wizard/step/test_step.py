from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.wizard.step.fixed_step import FixedStep


def a_step(answers: str = "") -> Tuple[FixedStep, TtyProbe]:
    probe = TtyProbe(answers=answers)
    return FixedStep(TerminalConsole(probe=probe)), probe


def from_interview() -> WizardAnswers:
    return WizardAnswers(
        languages=[LanguageChoice(id="python"), LanguageChoice(id="typescript")],
        from_interview=["languages"],
    )


class TestStep:
    def test_a_step_that_was_not_answered_in_the_interview_asks_its_questions(self) -> None:
        step, _ = a_step()
        result = step.answer(WizardAnswers())
        assert step.asked == 1
        assert [choice.id for choice in result.languages] == ["python"]

    def test_the_header_names_the_step_number_and_title_first(self) -> None:
        step, probe = a_step()
        step.answer(WizardAnswers())
        first = probe.output.getvalue().splitlines()[0]
        assert "Step 2 of 5" in first
        assert "Languages" in first

    def test_the_done_line_gives_the_step_and_its_answer(self) -> None:
        step, probe = a_step()
        step.answer(WizardAnswers())
        assert "Step 2 of 5 Languages: Python" in probe.output.getvalue()

    def test_a_header_with_a_subtitle_adds_it_after_a_dot(self) -> None:
        step, probe = a_step()
        step._header("Git host")
        assert "Step 2 of 5   Languages · Git host" in probe.output.getvalue()

    def test_an_answer_from_the_interview_is_marked_and_kept_on_request(self) -> None:
        step, probe = a_step("\n")
        step.answer(from_interview())
        text = probe.output.getvalue()
        assert "[from the interview]" in text
        assert "Python, Typescript" in text
        assert "(answered in INTERVIEW.md)" in text
        assert "Keep it? [Y/n]" in text

    def test_keeping_an_answer_from_the_interview_asks_nothing_else(self) -> None:
        step, _ = a_step("\n")
        result = step.answer(from_interview())
        assert step.asked == 0
        assert [choice.id for choice in result.languages] == ["python", "typescript"]
        assert result.from_interview == ["languages"]

    def test_changing_an_answer_from_the_interview_asks_again_and_drops_the_mark(self) -> None:
        step, _ = a_step("n\n")
        result = step.answer(from_interview())
        assert step.asked == 1
        assert [choice.id for choice in result.languages] == ["python"]
        assert "languages" not in result.from_interview

    def test_the_done_line_follows_a_kept_answer(self) -> None:
        step, probe = a_step("\n")
        step.answer(from_interview())
        assert "Step 2 of 5 Languages: Python, Typescript" in probe.output.getvalue()

    def test_the_answers_given_are_left_unchanged(self) -> None:
        step, _ = a_step()
        given = WizardAnswers()
        step.answer(given)
        assert given.languages == []

    def test_the_step_writes_no_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        step, _ = a_step()
        step.answer(WizardAnswers())
        assert list(tmp_path.iterdir()) == []
