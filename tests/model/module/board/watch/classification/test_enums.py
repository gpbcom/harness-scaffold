from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.watch.classification.enums import ClassifierReason, ClassifierVerdict

REASONS = {
    "CHOICE": "choice",
    "DISAGREEMENT": "disagreement",
    "NO_CHANGE": "no-change",
    "ONE_CHANGE": "one-change",
    "QUESTION": "question",
    "SEVERAL_CHANGES": "several-changes",
}
VERDICTS = {"NOT_SIMPLE": "not-simple", "SIMPLE": "simple"}


class TestEnums:
    @pytest.mark.parametrize(("enum", "values"), [(ClassifierReason, REASONS), (ClassifierVerdict, VERDICTS)])
    def test_each_enum_holds_exactly_the_pinned_values(self, enum: Type[Enum], values: Dict[str, str]) -> None:
        assert {name: member.value for name, member in enum.__members__.items()} == values
