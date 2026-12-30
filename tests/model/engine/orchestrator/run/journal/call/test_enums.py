from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus


class TestEnums:
    def test_call_status_has_its_members_with_kebab_case_values(self) -> None:
        assert {member.name: member.value for member in CallStatus} == {
            "DONE": "done",
            "FAILED": "failed",
            "REFUSED": "refused",
        }

    def test_call_status_is_a_str_enum(self) -> None:
        assert issubclass(CallStatus, StrEnum)

    def test_call_status_values_are_unique(self) -> None:
        values = [member.value for member in CallStatus]
        assert len(values) == len(set(values))
