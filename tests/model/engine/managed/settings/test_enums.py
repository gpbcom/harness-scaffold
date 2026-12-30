from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.managed.settings.enums import SettingsFormat


class TestEnums:
    def test_the_formats_have_their_values(self) -> None:
        assert SettingsFormat.JSON.value == "json"
        assert SettingsFormat.TOML.value == "toml"

    def test_the_formats_are_sorted_by_name(self) -> None:
        names: List[str] = [member.name for member in SettingsFormat]
        assert names == ["JSON", "TOML"]

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values: List[str] = [member.value for member in SettingsFormat]
        assert len(set(values)) == len(values)
        assert len(SettingsFormat.__members__) == len(values)

    def test_the_formats_are_strings(self) -> None:
        assert issubclass(SettingsFormat, StrEnum)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert SettingsFormat("toml") is SettingsFormat.TOML

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="yaml"):
            SettingsFormat("yaml")
