from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule
from hscaffold.model.module.ticket.schedule.size.exception import (
    SEInvalidSizeCalibrationException,
    SESizeCalibrationInvalidEstimateH,
    SESizeCalibrationInvalidMedianH,
    SESizeCalibrationInvalidRule,
    SESizeCalibrationInvalidSize,
    SESizeCalibrationInvalidTickets,
)
from hscaffold.model.module.ticket.schedule.size.size import SizeCalibration


def valid_data() -> Dict[str, JsonValue]:
    return {"size": "M", "tickets": 19, "estimate_h": 0.8, "rule": "median"}


class TestSizeCalibration:
    def test_defaults(self) -> None:
        size = SizeCalibration.model_validate(valid_data())

        assert size.median_h is None
        for name in ("size", "tickets", "estimate_h", "rule"):
            assert SizeCalibration.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        size = SizeCalibration(size=" L ", tickets=0, estimate_h=2, median_h=0.57, rule=CalibrationRule.RATIO)

        assert size.size == "L"
        assert size.tickets == 0
        assert size.estimate_h == 2.0
        assert size.median_h == 0.57
        assert size.rule is CalibrationRule.RATIO

    def test_none_becomes_the_default(self) -> None:
        size = SizeCalibration.model_validate({**valid_data(), "median_h": None})

        assert size.median_h is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("size", "", SESizeCalibrationInvalidSize),
            ("size", "  ", SESizeCalibrationInvalidSize),
            ("size", 5, SESizeCalibrationInvalidSize),
            ("size", None, SESizeCalibrationInvalidSize),
            ("tickets", -1, SESizeCalibrationInvalidTickets),
            ("tickets", True, SESizeCalibrationInvalidTickets),
            ("tickets", 1.5, SESizeCalibrationInvalidTickets),
            ("tickets", "2", SESizeCalibrationInvalidTickets),
            ("tickets", None, SESizeCalibrationInvalidTickets),
            ("estimate_h", -0.1, SESizeCalibrationInvalidEstimateH),
            ("estimate_h", True, SESizeCalibrationInvalidEstimateH),
            ("estimate_h", "0.8", SESizeCalibrationInvalidEstimateH),
            ("estimate_h", None, SESizeCalibrationInvalidEstimateH),
            ("median_h", -0.1, SESizeCalibrationInvalidMedianH),
            ("median_h", False, SESizeCalibrationInvalidMedianH),
            ("median_h", "0.5", SESizeCalibrationInvalidMedianH),
            ("rule", "mean", SESizeCalibrationInvalidRule),
            ("rule", 1, SESizeCalibrationInvalidRule),
            ("rule", None, SESizeCalibrationInvalidRule),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            SizeCalibration.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SizeCalibration.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        size = SizeCalibration.model_validate({**valid_data(), "median_h": 0.57})

        assert SizeCalibration.model_validate(size.model_dump()) == size
        assert SizeCalibration.model_validate_json(size.model_dump_json()) == size

    def test_the_model_is_frozen(self) -> None:
        size = SizeCalibration.model_validate(valid_data())

        with pytest.raises(ValidationError):
            size.tickets = 3

    @pytest.mark.parametrize(
        "exception",
        [
            SESizeCalibrationInvalidEstimateH,
            SESizeCalibrationInvalidMedianH,
            SESizeCalibrationInvalidRule,
            SESizeCalibrationInvalidSize,
            SESizeCalibrationInvalidTickets,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSizeCalibrationException)
        assert issubclass(SEInvalidSizeCalibrationException, SEInvalidModelException)
