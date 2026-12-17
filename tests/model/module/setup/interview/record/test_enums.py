from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.setup.interview.record.enums import RecordStatus


class TestEnums:
    def test_record_status_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in RecordStatus] == [
            ("CONFIRMED", "confirmed"),
            ("DRAFT", "draft"),
            ("IN_REVIEW", "in-review"),
        ]

    def test_record_status_is_a_string_enum(self) -> None:
        assert issubclass(RecordStatus, StrEnum)

    def test_record_status_values_are_unique(self) -> None:
        values = [member.value for member in RecordStatus]
        assert len(values) == len(set(values))

    def test_record_status_values_are_kebab_case(self) -> None:
        for member in RecordStatus:
            assert "_" not in member.value
