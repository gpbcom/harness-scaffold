from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.share.exception import (
    SECreditShareInvalidRequestsPerMinute,
    SECreditShareInvalidTokensPerMinute,
    SEInvalidCreditShareException,
)
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare


def a_share(**changes: JsonValue) -> CreditShare:
    data: Dict[str, JsonValue] = {"requests-per-minute": 10, "tokens-per-minute": 5000}
    data.update(changes)
    return CreditShare.model_validate(data)


class TestCreditShare:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("requests-per-minute", SECreditShareInvalidRequestsPerMinute),
            ("tokens-per-minute", SECreditShareInvalidTokensPerMinute),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"requests-per-minute": 10, "tokens-per-minute": 5000}
        assert CreditShare.model_validate(data).requests_per_minute == 10
        del data[field]
        with pytest.raises(exception):
            CreditShare.model_validate(data)

    def test_full_valid_construction(self) -> None:
        share = CreditShare(requests_per_minute=3, tokens_per_minute=900)
        assert share.requests_per_minute == 3
        assert share.tokens_per_minute == 900

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("requests-per-minute", SECreditShareInvalidRequestsPerMinute),
            ("tokens-per-minute", SECreditShareInvalidTokensPerMinute),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_share(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("requests-per-minute", True, SECreditShareInvalidRequestsPerMinute),
            ("requests-per-minute", False, SECreditShareInvalidRequestsPerMinute),
            ("requests-per-minute", -1, SECreditShareInvalidRequestsPerMinute),
            ("requests-per-minute", "10", SECreditShareInvalidRequestsPerMinute),
            ("requests-per-minute", 1.5, SECreditShareInvalidRequestsPerMinute),
            ("tokens-per-minute", True, SECreditShareInvalidTokensPerMinute),
            ("tokens-per-minute", -1, SECreditShareInvalidTokensPerMinute),
            ("tokens-per-minute", "5000", SECreditShareInvalidTokensPerMinute),
            ("tokens-per-minute", 2.5, SECreditShareInvalidTokensPerMinute),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_share(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_share(colour="red")

    def test_round_trip(self) -> None:
        share = a_share()
        assert CreditShare.model_validate(share.model_dump()) == share
        assert CreditShare.model_validate_json(share.model_dump_json()) == share

    def test_the_keys_are_kebab_case_in_the_json(self) -> None:
        dumped = a_share().model_dump_json()
        assert '"requests-per-minute":10' in dumped
        assert '"tokens-per-minute":5000' in dumped
        assert "_" not in dumped

    def test_zero_is_accepted_as_the_minimum(self) -> None:
        share = a_share(**{"requests-per-minute": 0, "tokens-per-minute": 0})
        assert share.requests_per_minute == 0
        assert share.tokens_per_minute == 0

    def test_the_minimums_are_pinned(self) -> None:
        assert CreditShare.REQUESTS_PER_MINUTE_MIN == 0
        assert CreditShare.TOKENS_PER_MINUTE_MIN == 0

    def test_the_share_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_share().requests_per_minute = 1  # type: ignore[misc]

    def test_every_exception_is_an_invalid_share_exception(self) -> None:
        assert issubclass(SEInvalidCreditShareException, SEInvalidModelException)
        assert issubclass(SECreditShareInvalidRequestsPerMinute, SEInvalidCreditShareException)
        assert issubclass(SECreditShareInvalidTokensPerMinute, SEInvalidCreditShareException)
