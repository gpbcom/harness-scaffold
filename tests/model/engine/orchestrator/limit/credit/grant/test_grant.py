from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.grant.exception import (
    SECreditGrantInvalidProvider,
    SECreditGrantInvalidShare,
    SECreditGrantInvalidShareId,
    SECreditGrantInvalidTakenAt,
    SECreditGrantInvalidTask,
    SEInvalidCreditGrantException,
)
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.share.exception import (
    SECreditShareInvalidRequestsPerMinute,
    SECreditShareInvalidTokensPerMinute,
)
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare

TAKEN = datetime(2026, 5, 1, 12, 0, 0, tzinfo=UTC)
SHARE_ID = "0123456789abcdef0123456789abcdef"


def valid_data() -> Dict[str, JsonValue]:
    return {
        "provider": "claude",
        "task": "T5.14-K02",
        "share": {"requests-per-minute": 10, "tokens-per-minute": 5000},
        "taken-at": TAKEN.isoformat(),
    }


def a_grant(**changes: JsonValue) -> CreditGrant:
    data = valid_data()
    data.update(changes)
    return CreditGrant.model_validate(data)


class TestCreditGrant:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("provider", SECreditGrantInvalidProvider),
            ("task", SECreditGrantInvalidTask),
            ("share", SECreditGrantInvalidShare),
            ("taken-at", SECreditGrantInvalidTakenAt),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        grant = CreditGrant.model_validate(valid_data())
        assert grant.share_id is None
        data = valid_data()
        del data[field]
        with pytest.raises(exception):
            CreditGrant.model_validate(data)

    def test_full_valid_construction(self) -> None:
        grant = CreditGrant(
            provider="claude",
            task="T5.14",
            share=CreditShare(requests_per_minute=1, tokens_per_minute=2),
            taken_at=TAKEN,
            share_id=SHARE_ID,
        )
        assert grant.provider == "claude"
        assert grant.task == "T5.14"
        assert grant.share == CreditShare(requests_per_minute=1, tokens_per_minute=2)
        assert grant.taken_at == TAKEN
        assert grant.share_id == SHARE_ID

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("provider", SECreditGrantInvalidProvider),
            ("task", SECreditGrantInvalidTask),
            ("share", SECreditGrantInvalidShare),
            ("taken-at", SECreditGrantInvalidTakenAt),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_grant(**{field: None})

    def test_none_for_the_share_id_stays_none(self) -> None:
        assert a_grant(**{"share-id": None}).share_id is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("provider", "Claude", SECreditGrantInvalidProvider),
            ("provider", "", SECreditGrantInvalidProvider),
            ("provider", "-claude", SECreditGrantInvalidProvider),
            ("provider", "cla_ude", SECreditGrantInvalidProvider),
            ("provider", True, SECreditGrantInvalidProvider),
            ("provider", 5, SECreditGrantInvalidProvider),
            ("task", "T5/14", SECreditGrantInvalidTask),
            ("task", "T5 14", SECreditGrantInvalidTask),
            ("task", "", SECreditGrantInvalidTask),
            ("task", ".T5", SECreditGrantInvalidTask),
            ("task", True, SECreditGrantInvalidTask),
            ("task", 5, SECreditGrantInvalidTask),
            ("share", "ten", SECreditGrantInvalidShare),
            ("share", 5, SECreditGrantInvalidShare),
            ("share", True, SECreditGrantInvalidShare),
            ("share", {"requests-per-minute": -1, "tokens-per-minute": 5}, SECreditShareInvalidRequestsPerMinute),
            ("share", {"requests-per-minute": 1, "tokens-per-minute": True}, SECreditShareInvalidTokensPerMinute),
            ("taken-at", "2026-05-01T12:00:00", SECreditGrantInvalidTakenAt),
            ("taken-at", datetime(2026, 5, 1, 12, 0, 0), SECreditGrantInvalidTakenAt),
            ("taken-at", "yesterday", SECreditGrantInvalidTakenAt),
            ("taken-at", 12, SECreditGrantInvalidTakenAt),
            ("share-id", "0123456789abcdef0123456789abcde", SECreditGrantInvalidShareId),
            ("share-id", "0123456789abcdef0123456789abcdef0", SECreditGrantInvalidShareId),
            ("share-id", "0123456789abcdef0123456789abcdeg", SECreditGrantInvalidShareId),
            ("share-id", "0123456789ABCDEF0123456789ABCDEF", SECreditGrantInvalidShareId),
            ("share-id", "", SECreditGrantInvalidShareId),
            ("share-id", True, SECreditGrantInvalidShareId),
            ("share-id", 5, SECreditGrantInvalidShareId),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_grant(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_grant(colour="red")

    def test_round_trip(self) -> None:
        grant = a_grant(**{"share-id": SHARE_ID})
        assert CreditGrant.model_validate(grant.model_dump()) == grant

    def test_a_grant_read_back_from_its_json_equals_the_original(self) -> None:
        grant = a_grant(**{"share-id": SHARE_ID})
        assert CreditGrant.model_validate_json(grant.model_dump_json()) == grant

    def test_a_grant_without_a_share_id_reads_back_from_its_json(self) -> None:
        grant = a_grant()
        assert CreditGrant.model_validate_json(grant.model_dump_json()) == grant

    def test_the_keys_are_kebab_case_in_the_json(self) -> None:
        dumped = a_grant(**{"share-id": SHARE_ID}).model_dump_json()
        assert '"taken-at"' in dumped
        assert '"share-id"' in dumped
        assert '"requests-per-minute"' in dumped
        assert "_" not in dumped

    def test_an_offset_time_is_stored_in_utc(self) -> None:
        grant = a_grant(**{"taken-at": "2026-05-01T14:00:00+02:00"})
        assert grant.taken_at == TAKEN
        assert grant.taken_at.utcoffset() == timedelta(0)

    def test_the_share_is_built_from_a_mapping(self) -> None:
        assert a_grant().share == CreditShare(requests_per_minute=10, tokens_per_minute=5000)

    @pytest.mark.parametrize("raw", [" claude ", "claude"])
    def test_a_provider_is_stripped(self, raw: str) -> None:
        assert a_grant(provider=raw).provider == "claude"

    @pytest.mark.parametrize("raw", [" T5.14 ", "T5.14"])
    def test_a_task_is_stripped(self, raw: str) -> None:
        assert a_grant(task=raw).task == "T5.14"

    def test_the_grant_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_grant().provider = "other"  # type: ignore[misc]

    def test_every_exception_is_an_invalid_grant_exception(self) -> None:
        assert issubclass(SEInvalidCreditGrantException, SEInvalidModelException)
        for exception in (
            SECreditGrantInvalidProvider,
            SECreditGrantInvalidShare,
            SECreditGrantInvalidShareId,
            SECreditGrantInvalidTakenAt,
            SECreditGrantInvalidTask,
        ):
            assert issubclass(exception, SEInvalidCreditGrantException)
