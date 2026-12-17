from __future__ import annotations

# Standard library imports
from enum import IntEnum

# First-party imports
from hscaffold.core.exception.enums import ExitCode


class TestEnums:
    def test_exit_code_has_exactly_four_members(self) -> None:
        assert {member.name: member.value for member in ExitCode} == {
            "SUCCESS": 0,
            "FAILURE": 1,
            "USAGE": 2,
            "CANCELLED": 130,
        }

    def test_exit_code_is_an_int_enum(self) -> None:
        assert issubclass(ExitCode, IntEnum)

    def test_exit_code_values_are_unique(self) -> None:
        values = [member.value for member in ExitCode]
        assert len(values) == len(set(values))

    def test_usage_converts_to_two(self) -> None:
        assert int(ExitCode.USAGE) == 2

    def test_cancelled_converts_to_one_hundred_and_thirty(self) -> None:
        assert int(ExitCode.CANCELLED) == 130
