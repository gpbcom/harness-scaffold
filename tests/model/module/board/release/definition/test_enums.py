from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState, ReleaseStepKind


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "values"),
        [
            (ReleaseDefinitionState, ["failed", "pending", "reached", "released", "releasing"]),
            (ReleaseStepKind, ["epic", "phase", "tickets"]),
        ],
    )
    def test_each_enum_has_exactly_its_pinned_values(self, enum: Type[StrEnum], values: List[str]) -> None:
        assert [member.value for member in enum] == values
        assert len(enum.__members__) == len(values)

    def test_the_states_are_named_after_their_values(self) -> None:
        assert ReleaseDefinitionState.FAILED == "failed"
        assert ReleaseDefinitionState.PENDING == "pending"
        assert ReleaseDefinitionState.REACHED == "reached"
        assert ReleaseDefinitionState.RELEASED == "released"
        assert ReleaseDefinitionState.RELEASING == "releasing"

    @pytest.mark.parametrize("name", ["FAILED", "PENDING", "REACHED", "RELEASED", "RELEASING"])
    def test_the_docstring_lists_each_state(self, name: str) -> None:
        assert f"{name}:" in str(ReleaseDefinitionState.__doc__)

    def test_the_step_kinds_are_named_after_their_values(self) -> None:
        assert ReleaseStepKind.EPIC == "epic"
        assert ReleaseStepKind.PHASE == "phase"
        assert ReleaseStepKind.TICKETS == "tickets"

    @pytest.mark.parametrize("enum", [ReleaseDefinitionState, ReleaseStepKind])
    def test_an_unknown_value_is_refused(self, enum: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="sprint"):
            enum("sprint")
