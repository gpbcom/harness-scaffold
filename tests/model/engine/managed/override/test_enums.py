from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.managed.override.enums import OverrideFormat, OverrideMode


class TestEnums:
    def test_the_formats_have_their_values(self) -> None:
        assert OverrideFormat.JSON.value == "json"
        assert OverrideFormat.TEXT.value == "text"
        assert OverrideFormat.TOML.value == "toml"
        assert OverrideFormat.YAML.value == "yaml"

    def test_the_modes_have_their_values(self) -> None:
        assert OverrideMode.EXTEND.value == "extend"
        assert OverrideMode.REPLACE.value == "replace"
        assert OverrideMode.THREE_WAY.value == "three-way"

    def test_the_formats_are_sorted_by_name(self) -> None:
        names: List[str] = [member.name for member in OverrideFormat]
        assert names == ["JSON", "TEXT", "TOML", "YAML"]

    def test_the_modes_are_sorted_by_name(self) -> None:
        names: List[str] = [member.name for member in OverrideMode]
        assert names == sorted(names)
        assert len(names) == 3

    @pytest.mark.parametrize("enum", [OverrideFormat, OverrideMode])
    def test_every_value_is_kebab_case(self, enum: Type[StrEnum]) -> None:
        for member in enum:
            assert "_" not in member.value
            assert member.value == member.value.lower()

    @pytest.mark.parametrize("enum", [OverrideFormat, OverrideMode])
    def test_every_value_maps_to_exactly_one_member(self, enum: Type[StrEnum]) -> None:
        values: List[str] = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert len(enum.__members__) == len(values)

    @pytest.mark.parametrize("enum", [OverrideFormat, OverrideMode])
    def test_each_enum_is_a_string_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert OverrideMode("extend") is OverrideMode.EXTEND
        assert OverrideFormat("yaml") is OverrideFormat.YAML
        assert OverrideFormat("toml") is OverrideFormat.TOML
        assert OverrideMode("three-way") is OverrideMode.THREE_WAY

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="merge"):
            OverrideMode("merge")
