from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.telemetry.exception import (
    SETelemetryBusyError,
    SETelemetryError,
    SETelemetryProjectMissingError,
    SETelemetryUnattendedError,
)


class TestTelemetryErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SETelemetryError, SEError)
        assert SETelemetryError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize(
        "error_class",
        [SETelemetryBusyError, SETelemetryProjectMissingError, SETelemetryUnattendedError],
    )
    def test_every_telemetry_error_is_a_telemetry_error(self, error_class: Type[SETelemetryError]) -> None:
        assert issubclass(error_class, SETelemetryError)

    @pytest.mark.parametrize(
        ("error_class", "code"),
        [
            (SETelemetryBusyError, ExitCode.FAILURE),
            (SETelemetryProjectMissingError, ExitCode.USAGE),
            (SETelemetryUnattendedError, ExitCode.USAGE),
        ],
    )
    def test_every_telemetry_error_has_its_exit_code(self, error_class: Type[SETelemetryError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize(
        "error_class",
        [SETelemetryError, SETelemetryBusyError, SETelemetryProjectMissingError, SETelemetryUnattendedError],
    )
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETelemetryError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
