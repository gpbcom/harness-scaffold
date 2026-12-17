from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.run.command.enums import FixedCommandStatus


class TestEnums:
    def test_the_statuses_have_their_values(self) -> None:
        assert FixedCommandStatus.DONE.value == "done"
        assert FixedCommandStatus.FAILED.value == "failed"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [status.value for status in FixedCommandStatus] == ["done", "failed"]

    @pytest.mark.parametrize("enum_class", [FixedCommandStatus])
    def test_every_value_is_kebab_case(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all("_" not in value and value == value.lower() for value in values)

    @pytest.mark.parametrize("enum_class", [FixedCommandStatus])
    def test_every_value_maps_to_exactly_one_member(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert len(set(values)) == len(values)
        assert len(enum_class.__members__) == len(list(enum_class))

    def test_a_member_is_built_from_its_value(self) -> None:
        assert FixedCommandStatus("failed") is FixedCommandStatus.FAILED

    def test_a_member_equals_its_value_string(self) -> None:
        assert FixedCommandStatus.DONE == "done"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="skipped"):
            FixedCommandStatus("skipped")
