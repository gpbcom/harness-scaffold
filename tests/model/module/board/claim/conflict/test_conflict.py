from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.claim.conflict.conflict import ClaimConflict
from hscaffold.model.module.board.claim.conflict.exception import (
    SEClaimConflictInvalidHolderAccount,
    SEClaimConflictInvalidHolderName,
    SEClaimConflictInvalidIdleDays,
    SEClaimConflictInvalidTicket,
    SEClaimConflictInvalidTitle,
    SEInvalidClaimConflictException,
)

VALID = {
    "ticket": "T6.09",
    "title": "Claims",
    "holder_name": "Ada",
    "holder_account": "ada-gh",
    "idle_days": 14,
}


class TestClaimConflict:
    def test_defaults(self) -> None:
        conflict = ClaimConflict.model_validate(VALID)
        assert conflict.ticket == "T6.09"
        assert conflict.title == "Claims"
        assert conflict.holder_name == "Ada"
        assert conflict.holder_account == "ada-gh"
        assert conflict.idle_days == 14
        assert conflict.holder_id is None
        assert conflict.since is None
        assert conflict.state is None
        assert conflict.pull_request is None
        assert conflict.last_activity_at is None
        assert conflict.can_take_over is False
        assert conflict.ready == []

    def test_full_valid_construction(self) -> None:
        moment = datetime(2026, 12, 22, 10, 0, tzinfo=UTC)
        conflict = ClaimConflict(
            ticket=" T6.09 ",
            title=" Claims ",
            holder_id="ada",
            holder_name=" Ada ",
            holder_account=" ada-gh ",
            since=moment,
            state="In progress",
            pull_request="https://example.org/pull/1",
            last_activity_at=moment,
            idle_days=0,
            can_take_over=True,
            ready=["T6.10", "T6.11"],
        )
        assert conflict.ticket == "T6.09"
        assert conflict.title == "Claims"
        assert conflict.holder_id == "ada"
        assert conflict.holder_name == "Ada"
        assert conflict.holder_account == "ada-gh"
        assert conflict.since == moment
        assert conflict.state == "In progress"
        assert conflict.pull_request == "https://example.org/pull/1"
        assert conflict.last_activity_at == moment
        assert conflict.idle_days == 0
        assert conflict.can_take_over is True
        assert conflict.ready == ["T6.10", "T6.11"]

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("holder_id", None),
            ("since", None),
            ("state", None),
            ("pull_request", None),
            ("last_activity_at", None),
            ("can_take_over", False),
            ("ready", []),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        assert getattr(ClaimConflict.model_validate({**VALID, field: None}), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEClaimConflictInvalidTicket),
            ("ticket", "P6", SEClaimConflictInvalidTicket),
            ("ticket", "E6.1", SEClaimConflictInvalidTicket),
            ("ticket", 3, SEClaimConflictInvalidTicket),
            ("ticket", True, SEClaimConflictInvalidTicket),
            ("ticket", None, SEClaimConflictInvalidTicket),
            ("title", "", SEClaimConflictInvalidTitle),
            ("title", "  ", SEClaimConflictInvalidTitle),
            ("title", 3, SEClaimConflictInvalidTitle),
            ("title", True, SEClaimConflictInvalidTitle),
            ("title", None, SEClaimConflictInvalidTitle),
            ("holder_name", "", SEClaimConflictInvalidHolderName),
            ("holder_name", "  ", SEClaimConflictInvalidHolderName),
            ("holder_name", 3, SEClaimConflictInvalidHolderName),
            ("holder_name", None, SEClaimConflictInvalidHolderName),
            ("holder_account", "", SEClaimConflictInvalidHolderAccount),
            ("holder_account", "  ", SEClaimConflictInvalidHolderAccount),
            ("holder_account", 3, SEClaimConflictInvalidHolderAccount),
            ("holder_account", None, SEClaimConflictInvalidHolderAccount),
            ("idle_days", -1, SEClaimConflictInvalidIdleDays),
            ("idle_days", True, SEClaimConflictInvalidIdleDays),
            ("idle_days", "14", SEClaimConflictInvalidIdleDays),
            ("idle_days", 1.5, SEClaimConflictInvalidIdleDays),
            ("idle_days", None, SEClaimConflictInvalidIdleDays),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ClaimConflict.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidClaimConflictException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize("field", ["ticket", "title", "holder_name", "holder_account", "idle_days"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises((SEInvalidClaimConflictException, ValidationError)):
            ClaimConflict.model_validate(values)

    @pytest.mark.parametrize("field", ["since", "last_activity_at"])
    def test_a_naive_datetime_is_refused(self, field: str) -> None:
        with pytest.raises((SEInvalidClaimConflictException, ValidationError)):
            ClaimConflict.model_validate({**VALID, field: datetime(2026, 12, 22, 10, 0)})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidClaimConflictException, ValidationError)):
            ClaimConflict.model_validate({**VALID, "colour": "red"})

    def test_zero_idle_days_means_never_released(self) -> None:
        assert ClaimConflict.model_validate({**VALID, "idle_days": 0}).idle_days == 0

    def test_round_trip(self) -> None:
        conflict = ClaimConflict.model_validate(
            {
                **VALID,
                "holder_id": "ada",
                "since": "2026-12-22T10:00:00+00:00",
                "state": "In progress",
                "pull_request": "https://example.org/pull/1",
                "last_activity_at": "2026-12-22T11:00:00+00:00",
                "can_take_over": True,
                "ready": ["T6.10"],
            }
        )
        dumped = conflict.model_dump(mode="json")
        assert dumped["ticket"] == "T6.09"
        assert dumped["holder_id"] == "ada"
        assert dumped["idle_days"] == 14
        assert dumped["ready"] == ["T6.10"]
        assert ClaimConflict.model_validate(dumped) == conflict
        assert ClaimConflict.model_validate_json(conflict.model_dump_json()) == conflict

    def test_the_model_is_frozen(self) -> None:
        conflict = ClaimConflict.model_validate(VALID)
        with pytest.raises(ValidationError):
            conflict.title = "other"  # type: ignore[misc]
