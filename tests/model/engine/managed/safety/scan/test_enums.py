from __future__ import annotations

from enum import StrEnum
from typing import Type

import pytest

from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer, SafetyScanKind


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (SafetyScanAnswer.OTHER, "other"),
            (SafetyScanAnswer.SKIP, "skip"),
            (SafetyScanAnswer.WRITE, "write"),
            (SafetyScanKind.COMMAND, "command"),
            (SafetyScanKind.NETWORK, "network"),
            (SafetyScanKind.SECRET, "secret"),
        ],
    )
    def test_each_member_has_its_kebab_case_value(self, member: StrEnum, value: str) -> None:
        assert member.value == value
        assert type(member)(value) is member
        assert "_" not in value

    @pytest.mark.parametrize("enum", [SafetyScanAnswer, SafetyScanKind])
    def test_each_enum_has_three_members(self, enum: Type[StrEnum]) -> None:
        assert len(list(enum)) == 3

    @pytest.mark.parametrize("enum", [SafetyScanAnswer, SafetyScanKind])
    def test_each_enum_is_a_string_enum_with_unique_values(self, enum: Type[StrEnum]) -> None:
        values = [member.value for member in enum]

        assert issubclass(enum, StrEnum)
        assert len(set(values)) == len(values)

    @pytest.mark.parametrize("enum", [SafetyScanAnswer, SafetyScanKind])
    def test_each_enum_lists_its_members_sorted_by_value(self, enum: Type[StrEnum]) -> None:
        values = [member.value for member in enum]

        assert values == sorted(values)

    @pytest.mark.parametrize("enum", [SafetyScanAnswer, SafetyScanKind])
    def test_an_unknown_value_is_refused(self, enum: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="clean"):
            enum("clean")
