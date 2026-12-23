from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.interface.adopt.account.enums import AccountKind


class TestEnums:
    def test_account_kind_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in AccountKind] == [("REAL", "real"), ("TEST", "test")]

    def test_account_kind_is_a_str_enum(self) -> None:
        assert issubclass(AccountKind, StrEnum)

    def test_account_kind_values_are_unique(self) -> None:
        values = [member.value for member in AccountKind]
        assert len(values) == len(set(values))
