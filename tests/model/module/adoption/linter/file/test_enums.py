from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason

PINNED: List[str] = ["no-reader", "unparsable"]


class TestEnums:
    def test_the_unread_file_reason_has_its_pinned_values_in_order(self) -> None:
        assert [member.value for member in UnreadFileReason] == PINNED

    @pytest.mark.parametrize("value", PINNED)
    def test_a_member_is_built_from_its_value(self, value: str) -> None:
        assert UnreadFileReason(value) == value

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            UnreadFileReason("no-such-value")

    def test_the_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in UnreadFileReason)
        assert UnreadFileReason.NO_READER.value == "no-reader"
