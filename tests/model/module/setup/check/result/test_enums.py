from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.setup.check.result.enums import CheckStatus


class TestEnums:
    def test_check_status_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in CheckStatus] == [
            ("FAIL", "fail"),
            ("OK", "ok"),
            ("WARN", "warn"),
        ]

    def test_check_status_is_a_str_enum(self) -> None:
        assert issubclass(CheckStatus, StrEnum)

    def test_check_status_values_are_unique(self) -> None:
        values = [member.value for member in CheckStatus]
        assert len(values) == len(set(values))

    def test_check_status_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value and member.value == member.value.lower() for member in CheckStatus)
