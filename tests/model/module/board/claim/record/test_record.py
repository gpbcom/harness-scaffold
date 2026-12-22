from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.exception import (
    SEClaimRecordActivityBeforeClaim,
    SEClaimRecordInvalidClaimedAt,
    SEClaimRecordInvalidHandedOverFrom,
    SEClaimRecordInvalidLastActivityAt,
    SEClaimRecordInvalidPerson,
    SEClaimRecordInvalidReleaseReason,
    SEClaimRecordInvalidTicket,
    SEClaimRecordInvalidVerified,
    SEInvalidClaimRecordException,
)
from hscaffold.model.module.board.claim.record.record import ClaimRecord

VALID = {
    "ticket": "T6.09",
    "person": "ada",
    "verified": "host-credential",
    "claimed-at": "2026-12-22T10:00:00+00:00",
    "last-activity-at": "2026-12-22T11:00:00+00:00",
}
NAIVE = datetime(2026, 12, 22, 10, 0, 0)


class TestClaimRecord:
    def test_defaults(self) -> None:
        record = ClaimRecord.model_validate(VALID)
        assert record.ticket == "T6.09"
        assert record.person == "ada"
        assert record.verified == ClaimVerification.HOST_CREDENTIAL
        assert record.claimed_at == datetime(2026, 12, 22, 10, 0, tzinfo=UTC)
        assert record.last_activity_at == datetime(2026, 12, 22, 11, 0, tzinfo=UTC)
        assert record.handed_over_from is None
        assert record.release_reason is None

    def test_full_valid_construction(self) -> None:
        record = ClaimRecord(
            ticket=" T6.09 ",
            person=" ada ",
            verified=ClaimVerification.STATED,
            claimed_at=datetime(2026, 12, 22, 10, 0, tzinfo=UTC),
            last_activity_at=datetime(2026, 12, 22, 10, 0, tzinfo=UTC),
            handed_over_from=" bob ",
            release_reason=ClaimReleaseReason.HANDED_OVER,
        )
        assert record.ticket == "T6.09"
        assert record.person == "ada"
        assert record.verified == ClaimVerification.STATED
        assert record.handed_over_from == "bob"
        assert record.release_reason == ClaimReleaseReason.HANDED_OVER

    @pytest.mark.parametrize(("field", "default"), [("handed-over-from", None), ("release-reason", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        record = ClaimRecord.model_validate({**VALID, field: None})
        assert getattr(record, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEClaimRecordInvalidTicket),
            ("ticket", "P6", SEClaimRecordInvalidTicket),
            ("ticket", "E6.1", SEClaimRecordInvalidTicket),
            ("ticket", "T6", SEClaimRecordInvalidTicket),
            ("ticket", 3, SEClaimRecordInvalidTicket),
            ("ticket", True, SEClaimRecordInvalidTicket),
            ("ticket", None, SEClaimRecordInvalidTicket),
            ("person", "", SEClaimRecordInvalidPerson),
            ("person", "  ", SEClaimRecordInvalidPerson),
            ("person", 3, SEClaimRecordInvalidPerson),
            ("person", True, SEClaimRecordInvalidPerson),
            ("person", None, SEClaimRecordInvalidPerson),
            ("verified", "git-config", SEClaimRecordInvalidVerified),
            ("verified", "", SEClaimRecordInvalidVerified),
            ("verified", 3, SEClaimRecordInvalidVerified),
            ("verified", True, SEClaimRecordInvalidVerified),
            ("verified", None, SEClaimRecordInvalidVerified),
            ("claimed-at", "2026-12-22T10:00:00", SEClaimRecordInvalidClaimedAt),
            ("claimed-at", NAIVE, SEClaimRecordInvalidClaimedAt),
            ("claimed-at", "yesterday", SEClaimRecordInvalidClaimedAt),
            ("claimed-at", 3, SEClaimRecordInvalidClaimedAt),
            ("claimed-at", True, SEClaimRecordInvalidClaimedAt),
            ("claimed-at", None, SEClaimRecordInvalidClaimedAt),
            ("last-activity-at", "2026-12-22T11:00:00", SEClaimRecordInvalidLastActivityAt),
            ("last-activity-at", NAIVE, SEClaimRecordInvalidLastActivityAt),
            ("last-activity-at", "yesterday", SEClaimRecordInvalidLastActivityAt),
            ("last-activity-at", 3, SEClaimRecordInvalidLastActivityAt),
            ("last-activity-at", True, SEClaimRecordInvalidLastActivityAt),
            ("last-activity-at", None, SEClaimRecordInvalidLastActivityAt),
            ("handed-over-from", "", SEClaimRecordInvalidHandedOverFrom),
            ("handed-over-from", "  ", SEClaimRecordInvalidHandedOverFrom),
            ("handed-over-from", 3, SEClaimRecordInvalidHandedOverFrom),
            ("handed-over-from", True, SEClaimRecordInvalidHandedOverFrom),
            ("release-reason", "expired", SEClaimRecordInvalidReleaseReason),
            ("release-reason", "", SEClaimRecordInvalidReleaseReason),
            ("release-reason", 3, SEClaimRecordInvalidReleaseReason),
            ("release-reason", True, SEClaimRecordInvalidReleaseReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ClaimRecord.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidClaimRecordException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize("field", ["ticket", "person", "verified", "claimed-at", "last-activity-at"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises((SEInvalidClaimRecordException, ValidationError)):
            ClaimRecord.model_validate(values)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidClaimRecordException, ValidationError)):
            ClaimRecord.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        record = ClaimRecord.model_validate(
            {**VALID, "handed-over-from": "bob", "release-reason": "handed-over", "verified": "stated"}
        )
        dumped = record.model_dump(mode="json", by_alias=True)
        assert list(dumped) == [
            "ticket",
            "person",
            "verified",
            "claimed-at",
            "last-activity-at",
            "handed-over-from",
            "release-reason",
        ]
        assert dumped["verified"] == "stated"
        assert dumped["handed-over-from"] == "bob"
        assert dumped["release-reason"] == "handed-over"
        assert ClaimRecord.model_validate(dumped) == record
        assert ClaimRecord.model_validate_json(record.model_dump_json(by_alias=True)) == record

    def test_the_field_names_are_accepted_as_well_as_the_aliases(self) -> None:
        record = ClaimRecord.model_validate(
            {
                "ticket": "T6.09",
                "person": "ada",
                "verified": "stated",
                "claimed_at": "2026-12-22T10:00:00+00:00",
                "last_activity_at": "2026-12-22T10:00:00+00:00",
                "handed_over_from": "bob",
                "release_reason": "done",
            }
        )
        assert record.handed_over_from == "bob"
        assert record.release_reason == ClaimReleaseReason.DONE

    def test_an_offset_datetime_is_normalised_to_utc(self) -> None:
        record = ClaimRecord.model_validate({**VALID, "claimed-at": "2026-12-22T12:00:00+02:00"})
        assert record.claimed_at == datetime(2026, 12, 22, 10, 0, tzinfo=UTC)
        assert record.claimed_at.utcoffset() == timedelta(0)

    def test_an_aware_datetime_object_is_normalised_to_utc(self) -> None:
        zone = timezone(timedelta(hours=-5))
        record = ClaimRecord.model_validate({**VALID, "last-activity-at": datetime(2026, 12, 22, 7, 0, tzinfo=zone)})
        assert record.last_activity_at == datetime(2026, 12, 22, 12, 0, tzinfo=UTC)
        assert record.last_activity_at.utcoffset() == timedelta(0)

    def test_an_activity_before_the_claim_is_refused(self) -> None:
        with pytest.raises(SEClaimRecordActivityBeforeClaim) as raised:
            ClaimRecord.model_validate({**VALID, "last-activity-at": "2026-12-22T09:59:59+00:00"})
        assert isinstance(raised.value, SEInvalidClaimRecordException)

    def test_an_activity_at_the_claim_instant_is_accepted(self) -> None:
        record = ClaimRecord.model_validate({**VALID, "last-activity-at": VALID["claimed-at"]})
        assert record.last_activity_at == record.claimed_at

    def test_the_model_is_frozen(self) -> None:
        record = ClaimRecord.model_validate(VALID)
        with pytest.raises(ValidationError):
            record.person = "bob"  # type: ignore[misc]
