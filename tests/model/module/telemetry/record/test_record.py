from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.model.module.telemetry.event.exception import SETelemetryEventInvalidCommand
from hscaffold.model.module.telemetry.record.exception import (
    SEInvalidTelemetryRecordException,
    SETelemetryRecordInvalidConsent,
    SETelemetryRecordInvalidEvents,
)
from hscaffold.model.module.telemetry.record.record import TelemetryRecord


def _event() -> Dict[str, JsonValue]:
    return {"command": "init", "outcome": "ok", "version": "0.1.0", "system": "linux"}


class TestTelemetryRecord:
    def test_defaults(self) -> None:
        record = TelemetryRecord()

        assert record.consent is None
        assert record.events == []

    def test_full_valid_construction(self) -> None:
        event = TelemetryEvent.model_validate(_event())

        record = TelemetryRecord(consent=TelemetryConsent.GRANTED, events=[event])

        assert record.consent is TelemetryConsent.GRANTED
        assert record.events == [event]

    def test_none_becomes_the_default(self) -> None:
        record = TelemetryRecord.model_validate({"consent": None, "events": None})

        assert record.consent is None
        assert record.events == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("consent", "maybe", SETelemetryRecordInvalidConsent),
            ("consent", "", SETelemetryRecordInvalidConsent),
            ("consent", 5, SETelemetryRecordInvalidConsent),
            ("consent", True, SETelemetryRecordInvalidConsent),
            ("events", "init", SETelemetryRecordInvalidEvents),
            ("events", 5, SETelemetryRecordInvalidEvents),
            ("events", True, SETelemetryRecordInvalidEvents),
            ("events", {"command": "init"}, SETelemetryRecordInvalidEvents),
            ("events", [{**_event(), "command": "Bad Path/x"}], SETelemetryEventInvalidCommand),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            TelemetryRecord.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TelemetryRecord.model_validate({"consent": "granted", "machine": "laptop"})

    def test_round_trip(self) -> None:
        record = TelemetryRecord.model_validate({"consent": "refused", "events": [_event(), _event()]})

        assert TelemetryRecord.model_validate(record.model_dump()) == record
        assert TelemetryRecord.model_validate_json(record.model_dump_json()) == record

    @pytest.mark.parametrize("consent", list(TelemetryConsent))
    def test_a_consent_is_accepted_as_its_string_value(self, consent: TelemetryConsent) -> None:
        assert TelemetryRecord.model_validate({"consent": consent.value}).consent is consent

    def test_events_are_accepted_as_mappings(self) -> None:
        record = TelemetryRecord.model_validate({"events": [_event()]})

        assert record.events == [
            TelemetryEvent(command="init", outcome=CommandOutcome.OK, version="0.1.0", system=SystemFamily.LINUX)
        ]

    def test_events_are_accepted_as_event_instances(self) -> None:
        event = TelemetryEvent.model_validate(_event())

        assert TelemetryRecord.model_validate({"events": [event]}).events == [event]

    def test_two_records_do_not_share_their_default_events(self) -> None:
        assert TelemetryRecord().events is not TelemetryRecord().events

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        record = TelemetryRecord()

        with pytest.raises(ValidationError):
            record.consent = TelemetryConsent.GRANTED

    @pytest.mark.parametrize("exception", [SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTelemetryRecordException)
        assert issubclass(SEInvalidTelemetryRecordException, SEInvalidModelException)
