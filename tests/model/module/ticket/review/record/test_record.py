from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.record.exception import (
    SEInvalidReviewRecordException,
    SEReviewRecordInvalidBlocking,
    SEReviewRecordInvalidFollowUps,
    SEReviewRecordInvalidMode,
    SEReviewRecordInvalidRounds,
    SEReviewRecordInvalidTicket,
    SEReviewRecordInvalidTree,
    SEReviewRecordSeverityMismatch,
)
from hscaffold.model.module.ticket.review.record.record import ReviewRecord

BLOCKING: Dict[str, JsonValue] = {"severity": "blocking", "text": "Fix this."}
FOLLOW_UP: Dict[str, JsonValue] = {"severity": "follow-up", "text": "Later."}


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket": "T5.09", "mode": "full"}


class TestReviewRecord:
    def test_defaults(self) -> None:
        record = ReviewRecord.model_validate(valid_data())

        assert record.rounds == 0
        assert record.tree is None
        assert record.blocking == []
        assert record.follow_ups == []
        assert record.blocked is False
        assert ReviewRecord.ROUNDS_MIN == 0
        assert ReviewRecord.TICKET_PATTERN == r"^T\d+\.\d{2}$"
        for name in ("ticket", "mode"):
            assert ReviewRecord.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        blocking = ReviewFinding.model_validate(BLOCKING)
        follow_up = ReviewFinding.model_validate(FOLLOW_UP)

        record = ReviewRecord(
            ticket="T12.03",
            mode=ReviewMode.CONFIRM,
            rounds=2,
            tree=" abc123 ",
            blocking=[blocking],
            follow_ups=[follow_up],
        )

        assert record.ticket == "T12.03"
        assert record.mode is ReviewMode.CONFIRM
        assert record.rounds == 2
        assert record.tree == "abc123"
        assert record.blocking == [blocking]
        assert record.follow_ups == [follow_up]

    @pytest.mark.parametrize(
        ("field", "default"), [("rounds", 0), ("tree", None), ("blocking", []), ("follow-ups", [])]
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        record = ReviewRecord.model_validate(data)

        assert getattr(record, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEReviewRecordInvalidTicket),
            ("ticket", "5.09", SEReviewRecordInvalidTicket),
            ("ticket", "T5.9", SEReviewRecordInvalidTicket),
            ("ticket", "T5.099", SEReviewRecordInvalidTicket),
            ("ticket", 5, SEReviewRecordInvalidTicket),
            ("ticket", None, SEReviewRecordInvalidTicket),
            ("mode", "partial", SEReviewRecordInvalidMode),
            ("mode", "", SEReviewRecordInvalidMode),
            ("mode", 5, SEReviewRecordInvalidMode),
            ("mode", None, SEReviewRecordInvalidMode),
            ("rounds", -1, SEReviewRecordInvalidRounds),
            ("rounds", True, SEReviewRecordInvalidRounds),
            ("rounds", "2", SEReviewRecordInvalidRounds),
            ("tree", "", SEReviewRecordInvalidTree),
            ("tree", "  ", SEReviewRecordInvalidTree),
            ("tree", 5, SEReviewRecordInvalidTree),
            ("blocking", "one", SEReviewRecordInvalidBlocking),
            ("blocking", [5], SEReviewRecordInvalidBlocking),
            ("follow-ups", "one", SEReviewRecordInvalidFollowUps),
            ("follow-ups", [5], SEReviewRecordInvalidFollowUps),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ReviewRecord.model_validate(data)

    def test_a_follow_up_placed_in_blocking_is_refused(self) -> None:
        with pytest.raises(SEReviewRecordSeverityMismatch):
            ReviewRecord.model_validate({**valid_data(), "blocking": [FOLLOW_UP]})

    def test_a_blocking_finding_placed_in_follow_ups_is_refused(self) -> None:
        with pytest.raises(SEReviewRecordSeverityMismatch):
            ReviewRecord.model_validate({**valid_data(), "follow-ups": [BLOCKING]})

    @pytest.mark.parametrize(("blocking", "expected"), [([], False), ([BLOCKING], True), ([BLOCKING, BLOCKING], True)])
    def test_blocked_is_true_only_when_a_blocking_finding_is_left(self, blocking: JsonValue, expected: bool) -> None:
        record = ReviewRecord.model_validate({**valid_data(), "blocking": blocking, "follow-ups": [FOLLOW_UP]})

        assert record.blocked is expected

    def test_follow_ups_is_written_with_its_kebab_case_alias(self) -> None:
        record = ReviewRecord.model_validate({**valid_data(), "follow-ups": [FOLLOW_UP]})

        dumped = record.model_dump(by_alias=True)

        assert "follow-ups" in dumped
        assert "follow_ups" not in dumped
        assert len(dumped["follow-ups"]) == 1

    def test_the_field_name_follow_ups_is_also_accepted(self) -> None:
        record = ReviewRecord.model_validate({**valid_data(), "follow_ups": [FOLLOW_UP]})

        assert len(record.follow_ups) == 1

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReviewRecord.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        record = ReviewRecord.model_validate(
            {**valid_data(), "rounds": 1, "tree": "abc", "blocking": [BLOCKING], "follow-ups": [FOLLOW_UP]}
        )

        assert ReviewRecord.model_validate(record.model_dump(by_alias=True)) == record
        assert ReviewRecord.model_validate_json(record.model_dump_json(by_alias=True)) == record

    def test_the_model_is_frozen(self) -> None:
        record = ReviewRecord.model_validate(valid_data())

        with pytest.raises(ValidationError):
            record.rounds = 3

    @pytest.mark.parametrize(
        "exception",
        [
            SEReviewRecordInvalidBlocking,
            SEReviewRecordInvalidFollowUps,
            SEReviewRecordInvalidMode,
            SEReviewRecordInvalidRounds,
            SEReviewRecordInvalidTicket,
            SEReviewRecordInvalidTree,
            SEReviewRecordSeverityMismatch,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReviewRecordException)
        assert issubclass(SEInvalidReviewRecordException, SEInvalidModelException)
