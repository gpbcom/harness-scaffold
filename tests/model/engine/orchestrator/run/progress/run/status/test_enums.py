from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState


class TestEnums:
    def test_run_watch_state_has_its_members_with_their_values(self) -> None:
        assert {member.name: member.value for member in RunWatchState} == {
            "ENDED": "ended",
            "FAILED": "failed",
            "LIVE": "live",
            "MERGED": "merged",
            "STALLED": "stalled",
            "STOPPED": "stopped",
        }

    def test_run_watch_state_is_a_str_enum(self) -> None:
        assert issubclass(RunWatchState, StrEnum)

    def test_run_watch_state_values_are_unique(self) -> None:
        values = [member.value for member in RunWatchState]
        assert len(values) == len(set(values))

    def test_run_watch_state_values_hold_no_underscore(self) -> None:
        assert all("_" not in member.value for member in RunWatchState)
