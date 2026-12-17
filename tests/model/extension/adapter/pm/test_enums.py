from __future__ import annotations

# Standard library imports
from enum import Enum, StrEnum
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)

PINNED: List[Tuple[Type[Enum], List[Tuple[str, str]]]] = [
    (BoardItemKind, [("EPIC", "epic"), ("PHASE", "phase"), ("TICKET", "ticket")]),
    (
        FiledIssueKind,
        [("AMBIGUITY", "ambiguity"), ("BUG", "bug"), ("CUSTOMER", "customer"), ("USABILITY", "usability")],
    ),
    (LinkKind, [("BLOCKED_BY", "blocked-by"), ("PARENT", "parent")]),
    (
        PmCapability,
        [
            ("ASSIGNEES", "assignees"),
            ("BLOCKED_BY_LINKS", "blocked-by-links"),
            ("LABELS", "labels"),
            ("MILESTONES", "milestones"),
            ("PARENT_LINKS", "parent-links"),
            ("TRANSITIONS", "transitions"),
        ],
    ),
    (
        TicketState,
        [
            ("BACKLOG", "backlog"),
            ("DONE", "done"),
            ("IN_REVIEW", "in-review"),
            ("PLANNED", "planned"),
            ("READY", "ready"),
            ("RUNNING", "running"),
        ],
    ),
]
ENUMS: List[Type[Enum]] = [enum for enum, _ in PINNED]


class TestEnums:
    @pytest.mark.parametrize(("enum", "members"), PINNED)
    def test_each_enum_holds_exactly_the_pinned_members_and_values(
        self, enum: Type[Enum], members: List[Tuple[str, str]]
    ) -> None:
        assert [(member.name, member.value) for member in enum] == members

    @pytest.mark.parametrize("enum", ENUMS)
    def test_each_enum_is_a_string_enum(self, enum: Type[Enum]) -> None:
        assert issubclass(enum, StrEnum)

    @pytest.mark.parametrize("enum", ENUMS)
    def test_no_enum_holds_a_duplicate_value(self, enum: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum]
        assert len(set(values)) == len(values)

    @pytest.mark.parametrize("enum", ENUMS)
    def test_no_value_holds_an_underscore(self, enum: Type[Enum]) -> None:
        assert all("_" not in member.value for member in enum)
