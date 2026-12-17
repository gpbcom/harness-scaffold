from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState


class TestEnums:
    def test_interview_part_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in InterviewPart] == [
            ("FUNCTIONAL", "functional"),
            ("TECHNICAL", "technical"),
        ]

    def test_topic_state_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in TopicState] == [
            ("ANSWERED", "answered"),
            ("IN_PROGRESS", "in-progress"),
            ("NOT_APPLICABLE", "not-applicable"),
            ("OPEN", "open"),
            ("PENDING", "pending"),
            ("TO_REVIEW", "to-review"),
        ]

    @pytest.mark.parametrize("enum", [InterviewPart, TopicState])
    def test_every_enum_is_a_string_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)

    @pytest.mark.parametrize("enum", [InterviewPart, TopicState])
    def test_every_enum_has_unique_kebab_case_values(self, enum: Type[StrEnum]) -> None:
        values = [member.value for member in enum]
        assert len(values) == len(set(values))
        for value in values:
            assert "_" not in value
