from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.exception import (
    SECreditWaitInvalidProvider,
    SECreditWaitInvalidReason,
    SECreditWaitInvalidTask,
    SECreditWaitInvalidUntil,
    SECreditWaitRateLimitedWithoutUntil,
    SEInvalidCreditWaitException,
)
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait

UNTIL = datetime(2026, 5, 1, 12, 34, 56, tzinfo=UTC)


def valid_data() -> Dict[str, JsonValue]:
    return {"task": "T5.14-K02", "provider": "claude", "reason": "requests-spent"}


def a_wait(**changes: JsonValue) -> CreditWait:
    data = valid_data()
    data.update(changes)
    return CreditWait.model_validate(data)


class TestCreditWait:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("task", SECreditWaitInvalidTask),
            ("provider", SECreditWaitInvalidProvider),
            ("reason", SECreditWaitInvalidReason),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        assert CreditWait.model_validate(valid_data()).until is None
        data = valid_data()
        del data[field]
        with pytest.raises(exception):
            CreditWait.model_validate(data)

    def test_full_valid_construction(self) -> None:
        wait = CreditWait(task="T5.14", provider="claude", reason=CreditWaitReason.RATE_LIMITED, until=UNTIL)
        assert wait.task == "T5.14"
        assert wait.provider == "claude"
        assert wait.reason is CreditWaitReason.RATE_LIMITED
        assert wait.until == UNTIL

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("task", SECreditWaitInvalidTask),
            ("provider", SECreditWaitInvalidProvider),
            ("reason", SECreditWaitInvalidReason),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_wait(**{field: None})

    def test_none_for_until_stays_none(self) -> None:
        assert a_wait(until=None).until is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("task", "T5/14", SECreditWaitInvalidTask),
            ("task", "T5 14", SECreditWaitInvalidTask),
            ("task", "", SECreditWaitInvalidTask),
            ("task", True, SECreditWaitInvalidTask),
            ("provider", "Claude", SECreditWaitInvalidProvider),
            ("provider", "", SECreditWaitInvalidProvider),
            ("provider", True, SECreditWaitInvalidProvider),
            ("provider", 5, SECreditWaitInvalidProvider),
            ("reason", "sleeping", SECreditWaitInvalidReason),
            ("reason", "", SECreditWaitInvalidReason),
            ("reason", True, SECreditWaitInvalidReason),
            ("reason", 5, SECreditWaitInvalidReason),
            ("until", "2026-05-01T12:00:00", SECreditWaitInvalidUntil),
            ("until", datetime(2026, 5, 1, 12, 0, 0), SECreditWaitInvalidUntil),
            ("until", "soon", SECreditWaitInvalidUntil),
            ("until", 12, SECreditWaitInvalidUntil),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_wait(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_wait(colour="red")

    def test_round_trip(self) -> None:
        wait = a_wait(reason="rate-limited", until=UNTIL.isoformat())
        assert CreditWait.model_validate(wait.model_dump()) == wait
        assert CreditWait.model_validate_json(wait.model_dump_json()) == wait

    def test_a_reason_is_built_from_its_value_or_its_member(self) -> None:
        assert a_wait(reason="tokens-spent").reason is CreditWaitReason.TOKENS_SPENT
        assert a_wait(reason=CreditWaitReason.TOKENS_SPENT).reason is CreditWaitReason.TOKENS_SPENT

    def test_an_offset_time_is_stored_in_utc(self) -> None:
        wait = a_wait(reason="rate-limited", until="2026-05-01T14:34:56+02:00")
        assert wait.until == UNTIL
        assert wait.until is not None
        assert wait.until.utcoffset() == timedelta(0)

    def test_a_rate_limited_wait_without_until_is_refused(self) -> None:
        with pytest.raises(SECreditWaitRateLimitedWithoutUntil):
            a_wait(reason="rate-limited")

    def test_a_rate_limited_wait_with_a_none_until_is_refused(self) -> None:
        with pytest.raises(SECreditWaitRateLimitedWithoutUntil):
            a_wait(reason="rate-limited", until=None)

    @pytest.mark.parametrize("reason", ["requests-spent", "tokens-spent"])
    def test_a_spent_wait_needs_no_until(self, reason: str) -> None:
        assert a_wait(reason=reason).until is None

    @pytest.mark.parametrize(
        ("reason", "until", "text"),
        [
            ("rate-limited", UNTIL.isoformat(), "waiting for credit: claude, rate limited until 12:34:56 UTC"),
            ("requests-spent", None, "waiting for credit: claude, requests per minute spent"),
            ("tokens-spent", None, "waiting for credit: claude, tokens per minute spent"),
        ],
    )
    def test_the_summary_is_the_exact_text_of_the_reason(self, reason: str, until: JsonValue, text: str) -> None:
        assert a_wait(reason=reason, until=until).summary == text

    @pytest.mark.parametrize(
        ("reason", "until"),
        [("rate-limited", UNTIL.isoformat()), ("requests-spent", None), ("tokens-spent", None)],
    )
    def test_every_summary_holds_waiting_and_the_provider(self, reason: str, until: JsonValue) -> None:
        summary = a_wait(reason=reason, until=until, provider="openai").summary
        assert "waiting" in summary
        assert "openai" in summary

    def test_the_summary_shows_the_until_in_utc(self) -> None:
        summary = a_wait(reason="rate-limited", until="2026-05-01T14:34:56+02:00").summary
        assert summary.endswith("until 12:34:56 UTC")

    def test_the_wait_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_wait().task = "other"  # type: ignore[misc]

    def test_every_exception_is_an_invalid_wait_exception(self) -> None:
        assert issubclass(SEInvalidCreditWaitException, SEInvalidModelException)
        for exception in (
            SECreditWaitInvalidProvider,
            SECreditWaitInvalidReason,
            SECreditWaitInvalidTask,
            SECreditWaitInvalidUntil,
            SECreditWaitRateLimitedWithoutUntil,
        ):
            assert issubclass(exception, SEInvalidCreditWaitException)
