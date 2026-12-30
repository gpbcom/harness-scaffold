from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind


class TestEnums:
    def test_journal_event_kind_has_its_four_members_sorted_by_name(self) -> None:
        assert [(member.name, member.value) for member in JournalEventKind] == [
            ("END", "end"),
            ("LAUNCH", "launch"),
            ("START", "start"),
            ("STOP", "stop"),
        ]

    def test_journal_event_kind_is_a_str_enum(self) -> None:
        assert issubclass(JournalEventKind, StrEnum)

    def test_journal_event_kind_values_are_kebab_case(self) -> None:
        assert all(member.value == member.value.lower() and "_" not in member.value for member in JournalEventKind)
