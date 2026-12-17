from __future__ import annotations

from enum import StrEnum

import pytest

from hscaffold.model.engine.managed.drift.finding.enums import DriftState


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (DriftState.DRIFTED, "drifted"),
            (DriftState.MISSING, "missing"),
            (DriftState.UNREADABLE, "unreadable"),
        ],
    )
    def test_each_drift_state_has_its_kebab_case_value(self, member: DriftState, value: str) -> None:
        assert member.value == value
        assert DriftState(value) is member
        assert "_" not in value

    def test_the_drift_state_has_three_members(self) -> None:
        assert len(list(DriftState)) == 3

    def test_the_drift_state_is_a_string_enum(self) -> None:
        assert issubclass(DriftState, StrEnum)
        assert DriftState.DRIFTED == "drifted"

    def test_every_drift_state_value_is_unique(self) -> None:
        values = [state.value for state in DriftState]
        assert len(set(values)) == len(values)

    def test_an_unknown_drift_state_is_refused(self) -> None:
        with pytest.raises(ValueError, match="clean"):
            DriftState("clean")
