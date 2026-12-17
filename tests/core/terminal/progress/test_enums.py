from __future__ import annotations

from hscaffold.core.terminal.progress.enums import StepState


class TestEnums:
    def test_step_state_members_and_values(self) -> None:
        assert {member.name: member.value for member in StepState} == {
            "DONE": "done",
            "FAILED": "failed",
            "PENDING": "pending",
            "RUNNING": "running",
            "SKIPPED": "skipped",
        }

    def test_step_state_values_are_unique(self) -> None:
        assert len({member.value for member in StepState}) == len(list(StepState))

    def test_step_state_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in StepState)
