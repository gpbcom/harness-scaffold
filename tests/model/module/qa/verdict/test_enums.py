from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.qa.verdict.enums import ScriptStatus


class TestEnums:
    def test_script_status_has_exactly_three_members(self) -> None:
        assert {member.name: member.value for member in ScriptStatus} == {
            "PASS": "pass",
            "FAIL": "fail",
            "FLAKY": "flaky",
        }

    def test_script_status_is_a_string_enum(self) -> None:
        assert issubclass(ScriptStatus, StrEnum)

    def test_script_status_values_are_unique(self) -> None:
        values = [member.value for member in ScriptStatus]
        assert len(values) == len(set(values))

    def test_script_status_is_built_from_its_value(self) -> None:
        assert ScriptStatus("flaky") is ScriptStatus.FLAKY
