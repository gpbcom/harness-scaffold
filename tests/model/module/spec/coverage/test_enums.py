from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.coverage.enums import SpecCoverageState


class TestEnums:
    def test_the_states_have_their_values(self) -> None:
        assert SpecCoverageState.COVERED.value == "covered"
        assert SpecCoverageState.EMPTY.value == "empty"
        assert SpecCoverageState.INVALID.value == "invalid"
        assert SpecCoverageState.MISSING.value == "missing"
        assert SpecCoverageState.STALE.value == "stale"

    def test_the_enum_has_exactly_its_pinned_members_in_order(self) -> None:
        assert [state.value for state in SpecCoverageState] == ["covered", "empty", "invalid", "missing", "stale"]

    def test_every_value_is_kebab_case(self) -> None:
        assert all("_" not in state.value and state.value == state.value.lower() for state in SpecCoverageState)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert SpecCoverageState("stale") is SpecCoverageState.STALE

    def test_a_member_equals_its_value_string(self) -> None:
        assert SpecCoverageState.MISSING == "missing"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="partial"):
            SpecCoverageState("partial")
