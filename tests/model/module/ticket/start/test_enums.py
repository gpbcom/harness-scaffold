from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState


class TestEnums:
    def test_the_start_places_have_their_values(self) -> None:
        expected: Dict[str, str] = {"CHECKOUT": "checkout", "WORKTREE": "worktree"}

        assert {place.name: place.value for place in StartPlace} == expected

    def test_the_start_states_have_their_values(self) -> None:
        expected: Dict[str, str] = {"DONE": "done", "HELD": "held", "READY": "ready", "REVIEW": "review"}

        assert {state.name: state.value for state in StartState} == expected

    def test_a_start_state_is_built_from_its_value(self) -> None:
        assert StartState("review") is StartState.REVIEW

    def test_an_unknown_start_place_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid StartPlace"):
            StartPlace("main")
