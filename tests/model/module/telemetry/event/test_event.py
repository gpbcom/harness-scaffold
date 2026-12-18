from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.model.module.telemetry.event.exception import (
    SEInvalidTelemetryEventException,
    SETelemetryEventInvalidCommand,
    SETelemetryEventInvalidOutcome,
    SETelemetryEventInvalidSystem,
    SETelemetryEventInvalidVersion,
)


def _data() -> Dict[str, JsonValue]:
    return {"command": "init", "outcome": "ok", "version": "0.1.0", "system": "linux"}


class TestTelemetryEvent:
    @pytest.mark.parametrize("field", ["command", "outcome", "version", "system"])
    def test_defaults(self, field: str) -> None:
        data = _data()
        del data[field]

        with pytest.raises(ValidationError):
            TelemetryEvent.model_validate(data)

    def test_full_valid_construction(self) -> None:
        event = TelemetryEvent(
            command="spec-init", outcome=CommandOutcome.FAILED, version="1.2.3+local.1", system=SystemFamily.WINDOWS
        )

        assert event.command == "spec-init"
        assert event.outcome is CommandOutcome.FAILED
        assert event.version == "1.2.3+local.1"
        assert event.system is SystemFamily.WINDOWS

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("command", SETelemetryEventInvalidCommand),
            ("outcome", SETelemetryEventInvalidOutcome),
            ("version", SETelemetryEventInvalidVersion),
            ("system", SETelemetryEventInvalidSystem),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = None

        with pytest.raises(exception):
            TelemetryEvent.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("command", "", SETelemetryEventInvalidCommand),
            ("command", "   ", SETelemetryEventInvalidCommand),
            ("command", 5, SETelemetryEventInvalidCommand),
            ("command", True, SETelemetryEventInvalidCommand),
            ("command", ["init"], SETelemetryEventInvalidCommand),
            ("command", "/home/me/project", SETelemetryEventInvalidCommand),
            ("command", "C:\\Users\\me", SETelemetryEventInvalidCommand),
            ("command", "spec init", SETelemetryEventInvalidCommand),
            ("command", "spec/init", SETelemetryEventInvalidCommand),
            ("command", "spec.init", SETelemetryEventInvalidCommand),
            ("command", "Init", SETelemetryEventInvalidCommand),
            ("command", "init\nrun", SETelemetryEventInvalidCommand),
            ("command", "1init", SETelemetryEventInvalidCommand),
            ("command", "-init", SETelemetryEventInvalidCommand),
            ("command", "a" * 33, SETelemetryEventInvalidCommand),
            ("outcome", "", SETelemetryEventInvalidOutcome),
            ("outcome", "crashed", SETelemetryEventInvalidOutcome),
            ("outcome", 5, SETelemetryEventInvalidOutcome),
            ("outcome", True, SETelemetryEventInvalidOutcome),
            ("version", "", SETelemetryEventInvalidVersion),
            ("version", 5, SETelemetryEventInvalidVersion),
            ("version", True, SETelemetryEventInvalidVersion),
            ("version", "/home/me/project", SETelemetryEventInvalidVersion),
            ("version", "C:\\Users\\me", SETelemetryEventInvalidVersion),
            ("version", "1.0 beta", SETelemetryEventInvalidVersion),
            ("version", "1.0\n", SETelemetryEventInvalidVersion),
            ("version", "1" * 65, SETelemetryEventInvalidVersion),
            ("system", "", SETelemetryEventInvalidSystem),
            ("system", "beos", SETelemetryEventInvalidSystem),
            ("system", 5, SETelemetryEventInvalidSystem),
            ("system", True, SETelemetryEventInvalidSystem),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            TelemetryEvent.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["path"] = "/home/me"

        with pytest.raises(ValidationError):
            TelemetryEvent.model_validate(data)

    def test_round_trip(self) -> None:
        event = TelemetryEvent.model_validate(_data())

        assert TelemetryEvent.model_validate(event.model_dump()) == event
        assert TelemetryEvent.model_validate_json(event.model_dump_json()) == event

    def test_the_fields_are_exactly_four_in_order(self) -> None:
        assert list(TelemetryEvent.model_fields) == ["command", "outcome", "version", "system"]

    @pytest.mark.parametrize("field", ["command", "outcome", "version", "system"])
    def test_every_field_has_a_description(self, field: str) -> None:
        assert TelemetryEvent.model_fields[field].description

    @pytest.mark.parametrize("command", ["a", "init", "spec-init", "a" * 32, "a1-b2"])
    def test_a_command_name_is_accepted(self, command: str) -> None:
        data = _data()
        data["command"] = command

        assert TelemetryEvent.model_validate(data).command == command

    @pytest.mark.parametrize("version", ["0.1.0.dev0", "1.2.3+local.1", "1!2.0", "1.0-rc1", "1" * 64])
    def test_a_version_is_accepted(self, version: str) -> None:
        data = _data()
        data["version"] = version

        assert TelemetryEvent.model_validate(data).version == version

    @pytest.mark.parametrize("outcome", list(CommandOutcome))
    def test_an_outcome_is_accepted_as_its_string_value(self, outcome: CommandOutcome) -> None:
        data = _data()
        data["outcome"] = outcome.value

        assert TelemetryEvent.model_validate(data).outcome is outcome

    @pytest.mark.parametrize("system", list(SystemFamily))
    def test_a_system_is_accepted_as_its_string_value(self, system: SystemFamily) -> None:
        data = _data()
        data["system"] = system.value

        assert TelemetryEvent.model_validate(data).system is system

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        event = TelemetryEvent.model_validate(_data())

        with pytest.raises(ValidationError):
            event.command = "other"

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("command", "/Secret/Path with space"),
            ("outcome", "secret-outcome-value"),
            ("version", "/secret/path value"),
            ("system", "secret-system-value"),
        ],
    )
    def test_no_exception_message_repeats_the_refused_value(self, field: str, value: str) -> None:
        data = _data()
        data[field] = value
        raised: List[Exception] = []

        try:
            TelemetryEvent.model_validate(data)
        except SEInvalidTelemetryEventException as error:
            raised.append(error)

        assert len(raised) == 1
        assert value not in str(raised[0])
        assert value.lower() not in str(raised[0]).lower()

    @pytest.mark.parametrize(
        "exception",
        [
            SETelemetryEventInvalidCommand,
            SETelemetryEventInvalidOutcome,
            SETelemetryEventInvalidSystem,
            SETelemetryEventInvalidVersion,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTelemetryEventException)
        assert issubclass(SEInvalidTelemetryEventException, SEInvalidModelException)
