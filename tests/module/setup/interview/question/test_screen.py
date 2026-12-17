from __future__ import annotations

import io
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart
from hscaffold.module.setup.interview.question.screen import QuestionScreen

ACTIONS = 'Type a number, or "later", "not applicable" or "back".'
FREE = "  0. Other: type your own answer"
NOTE = "A proposal counts as an answer only when you choose it."


def an_option(
    number: int,
    label: str,
    recommended: bool = False,
    proposed_from: Optional[str] = None,
    description: Optional[str] = None,
) -> QuestionOption:
    return QuestionOption(
        id=f"opt-{number}",
        label=label,
        description=description,
        recommended=recommended,
        proposed_from=proposed_from,
    )


def a_question(
    options: List[QuestionOption],
    harness_key: Optional[str] = None,
    part: InterviewPart = InterviewPart.TECHNICAL,
) -> InterviewQuestion:
    return InterviewQuestion(
        id="TT-02.q-02",
        topic_id="TT-02",
        topic_title="Git host",
        part=part,
        position=2,
        total=2,
        text="Which Git host will the project use?",
        options=options,
        harness_key=harness_key,
    )


def a_screen() -> Tuple[QuestionScreen, io.StringIO]:
    output = io.StringIO()
    console = TerminalConsole(probe=ModeProbe(stdout=output, plain=True))
    return QuestionScreen(console=console), output


def three_options() -> List[QuestionOption]:
    return [an_option(1, "GitHub", recommended=True), an_option(2, "GitLab"), an_option(3, "Bitbucket")]


class TestQuestionScreen:
    def test_the_screen_shows_the_question_line_then_the_text(self) -> None:
        lines = QuestionScreen().lines(a_question(three_options()))
        assert lines[0] == "Technical 2 of 2. TT-02 Git host."
        assert lines[1] == "Which Git host will the project use?"

    @pytest.mark.parametrize(
        ("part", "word"),
        [(InterviewPart.FUNCTIONAL, "Functional"), (InterviewPart.TECHNICAL, "Technical")],
    )
    def test_the_question_line_names_its_part(self, part: InterviewPart, word: str) -> None:
        lines = QuestionScreen().lines(a_question(three_options(), part=part))
        assert lines[0] == f"{word} 2 of 2. TT-02 Git host."

    def test_the_options_are_numbered_with_the_recommended_first_then_the_free_answer(self) -> None:
        lines = QuestionScreen().lines(a_question(three_options()))
        assert lines[2:6] == [
            "  1. GitHub (Recommended)",
            "  2. GitLab",
            "  3. Bitbucket",
            FREE,
        ]

    def test_the_whole_screen_matches_the_example_with_a_key(self) -> None:
        lines = QuestionScreen().lines(a_question(three_options(), harness_key="git.host"))
        assert lines == [
            "Technical 2 of 2. TT-02 Git host.",
            "Which Git host will the project use?",
            "  1. GitHub (Recommended)",
            "  2. GitLab",
            "  3. Bitbucket",
            FREE,
            "Used for: harness.yaml key git.host. Not asked again by hscaffold init.",
            ACTIONS,
        ]

    def test_the_key_line_is_absent_without_a_harness_key(self) -> None:
        lines = QuestionScreen().lines(a_question(three_options()))
        assert lines[-1] == ACTIONS
        assert not any(line.startswith("Used for:") for line in lines)

    def test_an_option_description_follows_its_label_after_two_spaces(self) -> None:
        options = [an_option(1, "GitHub", recommended=True, description="Hosted by GitHub."), an_option(2, "GitLab")]
        lines = QuestionScreen().lines(a_question(options))
        assert lines[2] == "  1. GitHub (Recommended)  Hosted by GitHub."

    def test_a_proposed_first_option_names_its_source_and_is_followed_by_the_proposal_note(self) -> None:
        options = [
            an_option(1, "GitHub", recommended=True, proposed_from="the repository remote"),
            an_option(2, "GitLab"),
        ]
        lines = QuestionScreen().lines(a_question(options))
        assert lines[2] == "  1. GitHub (Proposed, from the repository remote) (Recommended)"
        assert lines[4] == FREE
        assert lines[5] == NOTE

    def test_the_proposal_note_is_absent_when_nothing_is_proposed(self) -> None:
        lines = QuestionScreen().lines(a_question(three_options()))
        assert NOTE not in lines

    def test_a_question_with_no_option_shows_only_the_free_answer(self) -> None:
        lines = QuestionScreen().lines(a_question([]))
        assert lines == [
            "Technical 2 of 2. TT-02 Git host.",
            "Which Git host will the project use?",
            FREE,
            ACTIONS,
        ]

    def test_display_writes_exactly_the_lines_through_the_console(self) -> None:
        screen, output = a_screen()
        question = a_question(three_options(), harness_key="git.host")
        screen.display(question)
        assert output.getvalue() == "".join(f"{line}\n" for line in screen.lines(question))
