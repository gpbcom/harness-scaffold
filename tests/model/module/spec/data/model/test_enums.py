from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.data.model.enums import EntityVerdict, StorageGateState


class TestEnums:
    def test_the_verdicts_have_their_values_in_order(self) -> None:
        assert [verdict.value for verdict in EntityVerdict] == ["approved", "changed", "rejected"]
        assert EntityVerdict.APPROVED.value == "approved"
        assert EntityVerdict.CHANGED.value == "changed"
        assert EntityVerdict.REJECTED.value == "rejected"

    def test_the_gate_states_have_their_kebab_case_values_in_order(self) -> None:
        assert [state.value for state in StorageGateState] == ["lifted", "not-applicable", "open", "waiting"]
        assert StorageGateState.NOT_APPLICABLE.value == "not-applicable"

    @pytest.mark.parametrize("enum", [EntityVerdict, StorageGateState])
    def test_no_value_holds_an_underscore_and_every_value_is_unique(self, enum: Type[StrEnum]) -> None:
        values = [member.value for member in enum]

        assert all("_" not in value for value in values)
        assert len(set(values)) == len(values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert EntityVerdict("changed") is EntityVerdict.CHANGED
        assert StorageGateState("not-applicable") is StorageGateState.NOT_APPLICABLE
        assert StorageGateState.OPEN == "open"

    def test_an_unknown_verdict_is_refused(self) -> None:
        with pytest.raises(ValueError, match="maybe"):
            EntityVerdict("maybe")

    def test_a_snake_case_gate_state_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not_applicable"):
            StorageGateState("not_applicable")
