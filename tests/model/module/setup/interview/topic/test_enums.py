from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.topic.enums import PageKind, TopicGroup, TopicPart


class TestEnums:
    @pytest.mark.parametrize("enum_class", [PageKind, TopicGroup, TopicPart])
    def test_every_value_holds_no_underscore(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all("_" not in value for value in values)

    @pytest.mark.parametrize(
        ("enum_class", "values"),
        [
            (
                PageKind,
                [
                    "capability",
                    "decision",
                    "design",
                    "item",
                    "non-functional",
                    "persona",
                    "requirement",
                    "rule",
                    "vision",
                ],
            ),
            (
                TopicGroup,
                [
                    "ai",
                    "architecture",
                    "conventions",
                    "data",
                    "front-end",
                    "harness",
                    "interfaces",
                    "operations",
                    "quality",
                    "security",
                ],
            ),
            (TopicPart, ["functional", "technical"]),
        ],
    )
    def test_each_enum_holds_exactly_its_pinned_values(self, enum_class: Type[Enum], values: List[str]) -> None:
        assert [member.value for member in enum_class] == values

    @pytest.mark.parametrize("enum_class", [PageKind, TopicGroup, TopicPart])
    def test_the_members_are_sorted_by_name(self, enum_class: Type[Enum]) -> None:
        names: List[str] = [member.name for member in enum_class]

        assert names == sorted(names)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert PageKind("non-functional") is PageKind.NON_FUNCTIONAL
        assert TopicGroup("front-end") is TopicGroup.FRONT_END
        assert TopicPart("technical") is TopicPart.TECHNICAL
