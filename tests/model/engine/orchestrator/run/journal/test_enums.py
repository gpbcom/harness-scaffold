from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState


class TestEnums:
    def test_journal_task_state_has_its_members_with_kebab_case_values(self) -> None:
        assert {member.name: member.value for member in JournalTaskState} == {
            "BLOCKED": "blocked",
            "FAILED": "failed",
            "HANDED_OFF": "handed-off",
            "INTEGRATED": "integrated",
            "PENDING": "pending",
            "RUNNING": "running",
        }

    def test_journal_task_state_is_a_str_enum(self) -> None:
        assert issubclass(JournalTaskState, StrEnum)

    def test_journal_task_state_values_are_unique(self) -> None:
        values = [member.value for member in JournalTaskState]
        assert len(values) == len(set(values))

    def test_journal_task_state_values_hold_no_underscore(self) -> None:
        assert all("_" not in member.value for member in JournalTaskState)
