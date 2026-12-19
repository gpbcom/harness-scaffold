from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.change.enums import SpecChangeState


class TestEnums:
    def test_the_states_have_their_values_in_order(self) -> None:
        assert [(s.name, s.value) for s in SpecChangeState] == [
            ("ARCHIVED", "archived"),
            ("MERGED", "merged"),
            ("OPEN", "open"),
        ]

    @pytest.mark.parametrize("value", ["archived", "merged", "open"])
    def test_a_member_is_built_from_its_value(self, value: str) -> None:
        assert SpecChangeState(value) == value

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="nothing"):
            SpecChangeState("nothing")

    def test_a_value_holds_no_underscore(self) -> None:
        assert all("_" not in member.value for member in SpecChangeState)
