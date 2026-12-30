from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.lifecycle.change.enums import ChangeKind


class TestEnums:
    def test_change_kind_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in ChangeKind] == [
            ("ADDED", "added"),
            ("CHANGED", "changed"),
            ("DRIFTED", "drifted"),
            ("KEPT", "kept"),
            ("ORPHAN", "orphan"),
            ("REMOVED", "removed"),
            ("UNCHANGED", "unchanged"),
        ]

    def test_change_kind_is_a_string_enum(self) -> None:
        assert issubclass(ChangeKind, StrEnum)

    def test_change_kind_values_are_unique(self) -> None:
        values = [member.value for member in ChangeKind]
        assert len(values) == len(set(values))

    def test_change_kind_values_are_kebab_case(self) -> None:
        for member in ChangeKind:
            assert "_" not in member.value
            assert member.value == member.value.lower()
