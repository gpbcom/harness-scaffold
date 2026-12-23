from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome


class TestEnums:
    def test_the_outcomes_have_their_values(self) -> None:
        assert ReplayOutcome.NOT_REPRODUCED.value == "not-reproduced"
        assert ReplayOutcome.REPRODUCED.value == "reproduced"

    def test_the_enum_has_exactly_its_pinned_members(self) -> None:
        assert sorted(outcome.value for outcome in ReplayOutcome) == ["not-reproduced", "reproduced"]

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [outcome.value for outcome in ReplayOutcome]

        assert len(set(values)) == len(values)
        assert len(ReplayOutcome.__members__) == len(values)

    @pytest.mark.parametrize("value", [outcome.value for outcome in ReplayOutcome])
    def test_a_value_is_kebab_case_and_builds_its_member(self, value: str) -> None:
        assert "_" not in value
        assert value == value.lower()
        assert ReplayOutcome(value) == value

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="passed"):
            ReplayOutcome("passed")
