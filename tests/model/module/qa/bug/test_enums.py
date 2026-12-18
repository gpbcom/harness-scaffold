from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.bug.enums import BugState


class TestEnums:
    def test_the_states_have_their_values(self) -> None:
        assert BugState.NEW.value == "new"
        assert BugState.REPORTED.value == "reported"
        assert BugState.PASSING_ONCE.value == "passing-once"
        assert BugState.CLOSE_PROPOSED.value == "close-proposed"
        assert BugState.CLOSED.value == "closed"
        assert BugState.REOPENED.value == "reopened"
        assert BugState.WONT_FIX.value == "wont-fix"
        assert BugState.DUPLICATE.value == "duplicate"

    def test_the_enum_has_exactly_its_pinned_members(self) -> None:
        assert sorted(state.value for state in BugState) == sorted(
            [
                "new",
                "reported",
                "passing-once",
                "close-proposed",
                "closed",
                "reopened",
                "wont-fix",
                "duplicate",
            ]
        )

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [state.value for state in BugState]

        assert len(set(values)) == len(values)
        assert len(BugState.__members__) == len(values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert BugState("passing-once") is BugState.PASSING_ONCE

    def test_a_member_equals_its_value_string(self) -> None:
        assert BugState.CLOSED == "closed"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="archived"):
            BugState("archived")
