from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.ledger.exception import (
    SEInvalidNotifyLedgerException,
    SENotifyLedgerInvalidIds,
    SENotifyLedgerInvalidRetry,
    SENotifyLedgerOverlap,
)
from hscaffold.model.engine.orchestrator.notify.ledger.ledger import NotifyLedger
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification

SENT = "0000000000000001"
DROPPED = "0000000000000002"
RETRIED = "0000000000000003"


def _notification(notification_id: str) -> Notification:
    return Notification(
        id=notification_id,
        event=NotifyEvent.RUN_FAILED,
        project="harness-scaffold",
        summary="The run of T9.30 failed.",
        time=datetime(2026, 12, 30, 10, 15, 0, tzinfo=UTC),
    )


def _ledger() -> NotifyLedger:
    return NotifyLedger(sent=[SENT], dropped=[DROPPED], retry=[_notification(RETRIED)])


class TestNotifyLedger:
    def test_defaults(self) -> None:
        ledger = NotifyLedger()

        assert ledger.sent == []
        assert ledger.dropped == []
        assert ledger.retry == []

    def test_full_valid_construction(self) -> None:
        ledger = _ledger()

        assert ledger.sent == [SENT]
        assert ledger.dropped == [DROPPED]
        assert ledger.retry == [_notification(RETRIED)]

    def test_none_becomes_the_default(self) -> None:
        ledger = NotifyLedger.model_validate({"sent": None, "dropped": None, "retry": None})

        assert ledger == NotifyLedger()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("sent", SENT, SENotifyLedgerInvalidIds),
            ("sent", 3, SENotifyLedgerInvalidIds),
            ("sent", ["0123"], SENotifyLedgerInvalidIds),
            ("sent", [3], SENotifyLedgerInvalidIds),
            ("dropped", ["0123456789ABCDEF"], SENotifyLedgerInvalidIds),
            ("dropped", {}, SENotifyLedgerInvalidIds),
            ("retry", 3, SENotifyLedgerInvalidRetry),
            ("retry", [3], SENotifyLedgerInvalidRetry),
            ("retry", [{"id": RETRIED}], SENotifyLedgerInvalidRetry),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            NotifyLedger.model_validate({field: value})

        assert isinstance(raised.value, SEInvalidNotifyLedgerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            NotifyLedger.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        ledger = _ledger()

        assert NotifyLedger.model_validate(ledger.model_dump()) == ledger
        assert NotifyLedger.model_validate_json(ledger.model_dump_json()) == ledger

    def test_the_model_is_frozen(self) -> None:
        ledger = NotifyLedger()

        with pytest.raises(ValidationError):
            ledger.sent = [SENT]

    @pytest.mark.parametrize(
        ("sent", "dropped", "retried"),
        [(SENT, SENT, RETRIED), (SENT, DROPPED, SENT), (SENT, DROPPED, DROPPED)],
    )
    def test_an_id_in_two_lists_is_refused(self, sent: str, dropped: str, retried: str) -> None:
        with pytest.raises(SENotifyLedgerOverlap):
            NotifyLedger(sent=[sent], dropped=[dropped], retry=[_notification(retried)])

    @pytest.mark.parametrize("notification_id", [SENT, DROPPED, RETRIED])
    def test_it_knows_an_id_of_any_list(self, notification_id: str) -> None:
        assert _ledger().knows(notification_id) is True

    def test_it_does_not_know_an_id_it_does_not_hold(self) -> None:
        assert _ledger().knows("ffffffffffffffff") is False
