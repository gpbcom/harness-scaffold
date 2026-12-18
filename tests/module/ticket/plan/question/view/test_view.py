from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind
from hscaffold.model.module.ticket.plan.question.question import PlanQuestion
from hscaffold.module.ticket.plan.question.view.view import PlanQuestionView
from tests.module.ticket.plan.question.conftest import terminal

ANSWERS: Dict[PlanQuestionKind, List[PlanQuestionAnswer]] = {
    PlanQuestionKind.REQUIREMENT: [
        PlanQuestionAnswer.ADD_TASK,
        PlanQuestionAnswer.ADD_COVERS,
        PlanQuestionAnswer.KEEP,
        PlanQuestionAnswer.OTHER,
    ],
    PlanQuestionKind.DATA_MODEL: [PlanQuestionAnswer.CHANGE_FILE, PlanQuestionAnswer.KEEP, PlanQuestionAnswer.OTHER],
    PlanQuestionKind.COMPOSE_FILE: [PlanQuestionAnswer.CHANGE_FILE, PlanQuestionAnswer.KEEP, PlanQuestionAnswer.OTHER],
}
FINDING = "Nothing in this plan seems to cover it."


def a_question(kind: PlanQuestionKind) -> PlanQuestion:
    return PlanQuestion(kind=kind, subject="subject", finding=FINDING, options=ANSWERS[kind])


class TestPlanQuestionView:
    @pytest.mark.parametrize("kind", list(PlanQuestionKind))
    def test_display_prints_the_finding_then_the_options_numbered_with_the_recommended_first(
        self, kind: PlanQuestionKind
    ) -> None:
        console, out = terminal([])
        PlanQuestionView(console).display(a_question(kind))
        lines = out.getvalue().splitlines()
        labels = [PlanQuestionView.LABELS[kind][answer] for answer in ANSWERS[kind]]
        expected = [f"Clarification (plan): {FINDING}", f"  1. (Recommended) {labels[0]}"]
        expected += [f"  {number}. {label}" for number, label in enumerate(labels[1:], start=2)]
        assert [line.rstrip() for line in lines] == expected

    @pytest.mark.parametrize("kind", list(PlanQuestionKind))
    def test_display_marks_only_the_first_option_as_recommended(self, kind: PlanQuestionKind) -> None:
        console, out = terminal([])
        PlanQuestionView(console).display(a_question(kind))
        assert out.getvalue().count("(Recommended)") == 1

    @pytest.mark.parametrize("kind", list(PlanQuestionKind))
    def test_display_warning_prints_one_line_with_the_finding_and_the_options(self, kind: PlanQuestionKind) -> None:
        console, out = terminal([])
        PlanQuestionView(console).display_warning(a_question(kind))
        labels = [PlanQuestionView.LABELS[kind][answer] for answer in ANSWERS[kind]]
        options = ", ".join([f"{labels[0]} (recommended)", *labels[1:]])
        shown = out.getvalue()
        assert len(shown.strip().splitlines()) == 1
        assert f"clarification (plan) {FINDING} Options: {options}." in shown
        assert shown.count("(recommended)") == 1

    @pytest.mark.parametrize("kind", list(PlanQuestionKind))
    def test_every_answer_of_a_kind_has_a_label(self, kind: PlanQuestionKind) -> None:
        for answer in ANSWERS[kind]:
            assert PlanQuestionView.LABELS[kind][answer].strip() != ""

    def test_the_labels_are_the_specified_wording(self) -> None:
        labels = PlanQuestionView.LABELS
        assert labels[PlanQuestionKind.REQUIREMENT][PlanQuestionAnswer.ADD_TASK] == "Add a task that covers it"
        assert labels[PlanQuestionKind.DATA_MODEL][PlanQuestionAnswer.CHANGE_FILE] == (
            "Change the data model page in this plan"
        )
        assert labels[PlanQuestionKind.COMPOSE_FILE][PlanQuestionAnswer.CHANGE_FILE] == (
            "Change the one Compose file in this plan"
        )

    def test_the_view_is_a_terminal_view(self) -> None:
        console, _ = terminal([])
        assert isinstance(PlanQuestionView(console), TerminalView)
