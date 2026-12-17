from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.setup.interview.answer.enums import AnswerState


class TestEnums:
    def test_answer_state_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in AnswerState] == [
            ("ANSWERED", "answered"),
            ("NOT_APPLICABLE", "not-applicable"),
            ("OPEN", "open"),
            ("PROPOSED", "proposed"),
        ]

    def test_answer_state_is_a_string_enum(self) -> None:
        assert issubclass(AnswerState, StrEnum)

    def test_answer_state_values_are_unique(self) -> None:
        values = [member.value for member in AnswerState]
        assert len(values) == len(set(values))

    def test_answer_state_values_are_kebab_case(self) -> None:
        for member in AnswerState:
            assert "_" not in member.value
