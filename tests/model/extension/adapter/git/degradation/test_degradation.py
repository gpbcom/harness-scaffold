from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.degradation.exception import (
    SEDegradationInvalidInstead,
    SEDegradationInvalidOff,
    SEDegradationInvalidOperation,
    SEDegradationInvalidReason,
)


class TestDegradation:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {
            "operation": "open-pull-request",
            "reason": "plain Git has no pull request",
            "instead": "Merge by hand.",
        }

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        degradation = Degradation.model_validate(values)
        assert degradation.operation == "open-pull-request"
        assert degradation.reason == "plain Git has no pull request"
        assert degradation.instead == "Merge by hand."
        assert degradation.off is False

    def test_full_valid_construction(self) -> None:
        degradation = Degradation.model_validate(
            {"operation": " automerge ", "reason": " no host ", "instead": " merge by hand ", "off": True}
        )
        assert degradation.operation == "automerge"
        assert degradation.reason == "no host"
        assert degradation.instead == "merge by hand"
        assert degradation.off is True

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["off"] = None
        assert Degradation.model_validate(values).off is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("operation", None, SEDegradationInvalidOperation),
            ("operation", "", SEDegradationInvalidOperation),
            ("operation", "   ", SEDegradationInvalidOperation),
            ("operation", 3, SEDegradationInvalidOperation),
            ("reason", None, SEDegradationInvalidReason),
            ("reason", "", SEDegradationInvalidReason),
            ("reason", "   ", SEDegradationInvalidReason),
            ("reason", 3, SEDegradationInvalidReason),
            ("instead", None, SEDegradationInvalidInstead),
            ("instead", "", SEDegradationInvalidInstead),
            ("instead", "   ", SEDegradationInvalidInstead),
            ("instead", 3, SEDegradationInvalidInstead),
            ("off", 1, SEDegradationInvalidOff),
            ("off", "yes", SEDegradationInvalidOff),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            Degradation.model_validate(values)

    @pytest.mark.parametrize("field", ["operation", "reason", "instead"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, JsonValue], field: str) -> None:
        del values[field]
        refusals = (
            ValidationError,
            SEDegradationInvalidOperation,
            SEDegradationInvalidReason,
            SEDegradationInvalidInstead,
        )
        with pytest.raises(refusals):
            Degradation.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            Degradation.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        degradation = Degradation.model_validate({**values, "off": True})
        assert Degradation.model_validate(degradation.model_dump(mode="json")) == degradation
