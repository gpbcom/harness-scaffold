from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (PlanQuestionAnswer.ADD_COVERS, "add-covers"),
            (PlanQuestionAnswer.ADD_TASK, "add-task"),
            (PlanQuestionAnswer.CHANGE_FILE, "change-file"),
            (PlanQuestionAnswer.KEEP, "keep"),
            (PlanQuestionAnswer.OTHER, "other"),
            (PlanQuestionKind.COMPOSE_FILE, "compose-file"),
            (PlanQuestionKind.DATA_MODEL, "data-model"),
            (PlanQuestionKind.REQUIREMENT, "requirement"),
        ],
    )
    def test_each_member_has_its_value(self, member: PlanQuestionAnswer, value: str) -> None:
        assert member.value == value
        assert str(member) == value

    def test_the_answers_are_exactly_five(self) -> None:
        values: List[str] = [answer.value for answer in PlanQuestionAnswer]

        assert values == ["add-covers", "add-task", "change-file", "keep", "other"]

    def test_the_kinds_are_exactly_three(self) -> None:
        values: List[str] = [kind.value for kind in PlanQuestionKind]

        assert values == ["compose-file", "data-model", "requirement"]

    def test_a_member_is_built_from_its_value(self) -> None:
        assert PlanQuestionAnswer("add-task") is PlanQuestionAnswer.ADD_TASK
        assert PlanQuestionKind("data-model") is PlanQuestionKind.DATA_MODEL

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="skip"):
            PlanQuestionAnswer("skip")
        with pytest.raises(ValueError, match="screen"):
            PlanQuestionKind("screen")
