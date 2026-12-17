from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.degradation.exception import (
    SEDegradationInvalidAdapter,
    SEDegradationInvalidInstead,
    SEDegradationInvalidOperation,
    SEDegradationInvalidReason,
    SEInvalidDegradationException,
)

VALID = {"adapter": "github", "operation": "link", "reason": "No parent links.", "instead": "Link them by hand."}


class TestDegradation:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                Degradation.model_validate(data)

    def test_full_valid_construction(self) -> None:
        degradation = Degradation(adapter=" github ", operation=" link ", reason=" None. ", instead=" By hand. ")
        assert degradation.adapter == "github"
        assert degradation.operation == "link"
        assert degradation.reason == "None."
        assert degradation.instead == "By hand."

    def test_none_becomes_the_default(self) -> None:
        for field in VALID:
            with pytest.raises((SEInvalidDegradationException, ValidationError)):
                Degradation.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("adapter", "", SEDegradationInvalidAdapter),
            ("adapter", "   ", SEDegradationInvalidAdapter),
            ("adapter", 3, SEDegradationInvalidAdapter),
            ("operation", "", SEDegradationInvalidOperation),
            ("operation", "   ", SEDegradationInvalidOperation),
            ("operation", 3, SEDegradationInvalidOperation),
            ("reason", "", SEDegradationInvalidReason),
            ("reason", "   ", SEDegradationInvalidReason),
            ("reason", 3, SEDegradationInvalidReason),
            ("instead", "", SEDegradationInvalidInstead),
            ("instead", "   ", SEDegradationInvalidInstead),
            ("instead", 3, SEDegradationInvalidInstead),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            Degradation.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidDegradationException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidDegradationException, ValidationError)):
            Degradation.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        degradation = Degradation.model_validate(VALID)
        assert degradation.model_dump() == VALID
        assert Degradation.model_validate(degradation.model_dump()) == degradation
        assert Degradation.model_validate_json(degradation.model_dump_json()) == degradation

    def test_the_model_is_frozen(self) -> None:
        degradation = Degradation.model_validate(VALID)
        with pytest.raises(ValidationError):
            degradation.reason = "x"
