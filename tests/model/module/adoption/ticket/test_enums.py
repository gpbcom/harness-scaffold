from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarrySource, CarryStage, DoneCheck

PINNED: Dict[Type[StrEnum], Dict[str, str]] = {
    CardCheck: {"FOUND": "found", "MISSING": "missing", "NOT_CHECKED": "not-checked", "SEVERAL": "several"},
    CarrySource: {"BOOTSTRAP": "bootstrap", "ERP": "erp"},
    CarryStage: {
        "NOT_PLANNED": "not-planned",
        "AWAITING_APPROVAL": "awaiting-approval",
        "APPROVED": "approved",
        "STOPPED": "stopped",
        "CODE_REVIEW": "code-review",
        "PUSH_APPROVED": "push-approved",
        "PULL_REQUEST": "pull-request",
    },
    DoneCheck: {"DONE": "done", "NOT_CHECKED": "not-checked", "OPEN": "open"},
}


class TestEnums:
    @pytest.mark.parametrize("kind", list(PINNED))
    def test_each_enum_has_exactly_its_pinned_members_and_values(self, kind: Type[StrEnum]) -> None:
        assert {member.name: member.value for member in kind} == PINNED[kind]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_a_member_is_built_from_its_value(self, kind: Type[StrEnum]) -> None:
        for name, value in PINNED[kind].items():
            assert kind(value) is kind[name]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_an_unknown_value_is_refused(self, kind: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            kind("no-such-value")
