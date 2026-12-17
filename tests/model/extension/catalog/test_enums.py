from __future__ import annotations

# Standard library imports
import inspect
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.catalog import enums
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (ReasoningKind.EFFORT, "effort"),
            (ReasoningKind.REASONING_EFFORT, "reasoning-effort"),
            (ReasoningKind.THINKING_BUDGET, "thinking-budget"),
        ],
    )
    def test_each_reasoning_kind_has_its_kebab_case_value(self, member: ReasoningKind, value: str) -> None:
        assert member.value == value
        assert ReasoningKind(value) is member

    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (ReasoningLevel.LOW, "low"),
            (ReasoningLevel.MEDIUM, "medium"),
            (ReasoningLevel.HIGH, "high"),
        ],
    )
    def test_each_reasoning_level_has_its_kebab_case_value(self, member: ReasoningLevel, value: str) -> None:
        assert member.value == value
        assert ReasoningLevel(value) is member

    def test_the_reasoning_kind_has_three_members(self) -> None:
        assert len(list(ReasoningKind)) == 3

    def test_the_reasoning_level_has_three_members(self) -> None:
        assert len(list(ReasoningLevel)) == 3

    @pytest.mark.parametrize("enum", [ReasoningKind, ReasoningLevel])
    def test_every_value_is_unique_and_holds_no_underscore(self, enum: Type[Enum]) -> None:
        values = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert all("_" not in value for value in values)

    @pytest.mark.parametrize("enum", [ReasoningKind, ReasoningLevel])
    def test_an_alias_of_a_member_is_refused_by_unique(self, enum: Type[Enum]) -> None:
        assert len(enum.__members__) == len(list(enum))

    def test_the_enums_of_the_file_are_sorted_by_name(self) -> None:
        names: List[str] = [
            name
            for name, member in inspect.getmembers(enums, inspect.isclass)
            if issubclass(member, Enum) and member.__module__ == enums.__name__
        ]
        in_file_order = sorted(names, key=lambda name: inspect.getsourcelines(getattr(enums, name))[1])
        assert in_file_order == sorted(names)

    def test_an_unknown_reasoning_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="budget"):
            ReasoningKind("budget")

    def test_an_unknown_reasoning_level_is_refused(self) -> None:
        with pytest.raises(ValueError, match="extreme"):
            ReasoningLevel("extreme")
