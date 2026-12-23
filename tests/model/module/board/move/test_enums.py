from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.move.enums import BoardMoveOutcome, TicketStep

OUTCOMES = {
    "COLUMN_MISSING": "column-missing",
    "DEGRADED": "degraded",
    "MOVED": "moved",
    "NO_ITEM": "no-item",
    "NO_TOOL": "no-tool",
    "OFF": "off",
    "PENDING": "pending",
    "UNCHANGED": "unchanged",
}
STEPS = {
    "MERGED": "merged",
    "PLAN_WRITTEN": "plan-written",
    "PULL_REQUEST_OPEN": "pull-request-open",
    "RUN_STARTED": "run-started",
}


class TestEnums:
    @pytest.mark.parametrize(("enum", "values"), [(BoardMoveOutcome, OUTCOMES), (TicketStep, STEPS)])
    def test_each_enum_holds_exactly_the_pinned_values(self, enum: Type[Enum], values: Dict[str, str]) -> None:
        assert {name: member.value for name, member in enum.__members__.items()} == values

    @pytest.mark.parametrize("enum", [BoardMoveOutcome, TicketStep])
    def test_no_value_holds_an_underscore(self, enum: Type[Enum]) -> None:
        assert all("_" not in member.value for member in enum)
