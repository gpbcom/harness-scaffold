from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.hold.exception import (
    SECreditHoldInvalidBackoffStep,
    SECreditHoldInvalidMetBy,
    SECreditHoldInvalidReportedAt,
    SECreditHoldInvalidUntil,
    SEInvalidCreditHoldException,
)
from hscaffold.model.engine.orchestrator.limit.credit.hold.hold import CreditHold

UNTIL = datetime(2026, 5, 1, 12, 0, 0, tzinfo=UTC)
REPORTED = datetime(2026, 5, 1, 11, 59, 0, tzinfo=UTC)


def a_hold(**changes: JsonValue) -> CreditHold:
    data: Dict[str, JsonValue] = {"until": UNTIL.isoformat(), "reported-at": REPORTED.isoformat()}
    data.update(changes)
    return CreditHold.model_validate(data)


class TestCreditHold:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [("until", SECreditHoldInvalidUntil), ("reported-at", SECreditHoldInvalidReportedAt)],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        hold = a_hold()
        assert hold.backoff_step == 0
        assert hold.until == UNTIL
        assert hold.met_by is None
        data: Dict[str, JsonValue] = {"until": UNTIL.isoformat(), "reported-at": REPORTED.isoformat()}
        del data[field]
        with pytest.raises(exception):
            CreditHold.model_validate(data)

    def test_full_valid_construction(self) -> None:
        hold = CreditHold(until=UNTIL, reported_at=REPORTED, backoff_step=3, met_by="K02")
        assert hold.until == UNTIL
        assert hold.reported_at == REPORTED
        assert hold.backoff_step == 3
        assert hold.met_by == "K02"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("until", SECreditHoldInvalidUntil), ("reported-at", SECreditHoldInvalidReportedAt)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_hold(**{field: None})

    def test_none_for_the_backoff_step_becomes_zero(self) -> None:
        assert a_hold(**{"backoff-step": None}).backoff_step == 0

    def test_none_for_met_by_stays_none(self) -> None:
        assert a_hold(**{"met-by": None}).met_by is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("until", "2026-05-01T12:00:00", SECreditHoldInvalidUntil),
            ("until", datetime(2026, 5, 1, 12, 0, 0), SECreditHoldInvalidUntil),
            ("until", "tomorrow", SECreditHoldInvalidUntil),
            ("until", 12, SECreditHoldInvalidUntil),
            ("until", True, SECreditHoldInvalidUntil),
            ("reported-at", "2026-05-01T11:59:00", SECreditHoldInvalidReportedAt),
            ("reported-at", "", SECreditHoldInvalidReportedAt),
            ("reported-at", 12, SECreditHoldInvalidReportedAt),
            ("backoff-step", True, SECreditHoldInvalidBackoffStep),
            ("backoff-step", -1, SECreditHoldInvalidBackoffStep),
            ("backoff-step", "2", SECreditHoldInvalidBackoffStep),
            ("backoff-step", 1.5, SECreditHoldInvalidBackoffStep),
            ("met-by", "", SECreditHoldInvalidMetBy),
            ("met-by", "   ", SECreditHoldInvalidMetBy),
            ("met-by", 12, SECreditHoldInvalidMetBy),
            ("met-by", True, SECreditHoldInvalidMetBy),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_hold(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_hold(colour="red")

    def test_round_trip(self) -> None:
        changes: Dict[str, JsonValue] = {"backoff-step": 2, "met-by": "K02"}
        hold = a_hold(**changes)
        assert CreditHold.model_validate(hold.model_dump()) == hold
        assert CreditHold.model_validate_json(hold.model_dump_json()) == hold

    def test_the_keys_are_kebab_case_in_the_json(self) -> None:
        dumped = a_hold().model_dump_json()
        assert '"reported-at"' in dumped
        assert '"backoff-step"' in dumped
        assert '"met-by"' in dumped
        assert "_" not in dumped

    def test_met_by_is_stripped(self) -> None:
        assert a_hold(**{"met-by": "  K02 "}).met_by == "K02"

    def test_an_offset_time_is_stored_in_utc(self) -> None:
        hold = a_hold(until="2026-05-01T14:00:00+02:00")
        assert hold.until == UNTIL
        assert hold.until.utcoffset() == timedelta(0)

    def test_the_hold_is_active_just_before_until(self) -> None:
        assert a_hold().active(UNTIL - timedelta(microseconds=1)) is True

    def test_the_hold_is_not_active_at_until(self) -> None:
        assert a_hold().active(UNTIL) is False

    def test_the_hold_is_not_active_after_until(self) -> None:
        assert a_hold().active(UNTIL + timedelta(seconds=1)) is False

    def test_the_minimum_backoff_step_is_pinned(self) -> None:
        assert CreditHold.BACKOFF_STEP_MIN == 0

    def test_every_exception_is_an_invalid_hold_exception(self) -> None:
        assert issubclass(SEInvalidCreditHoldException, SEInvalidModelException)
        for exception in (
            SECreditHoldInvalidBackoffStep,
            SECreditHoldInvalidMetBy,
            SECreditHoldInvalidReportedAt,
            SECreditHoldInvalidUntil,
        ):
            assert issubclass(exception, SEInvalidCreditHoldException)
