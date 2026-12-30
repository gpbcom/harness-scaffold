from __future__ import annotations

from typing import List, Tuple, Type

import pytest

import hscaffold.model.extension.adapter.capture.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureDriverUnloadableError,
    SECaptureError,
    SECaptureRefusedError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureTimeoutError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)

ERRORS: List[Tuple[Type[SECaptureError], ExitCode]] = [
    (SECaptureDriverUnknownError, ExitCode.USAGE),
    (SECaptureDriverUnloadableError, ExitCode.USAGE),
    (SECaptureRefusedError, ExitCode.USAGE),
    (SECaptureStateNotReachedError, ExitCode.FAILURE),
    (SECaptureTargetUnreachableError, ExitCode.FAILURE),
    (SECaptureTimeoutError, ExitCode.FAILURE),
    (SECaptureUnavailableError, ExitCode.USAGE),
    (SECaptureUnsupportedInterfaceError, ExitCode.FAILURE),
]


class TestCaptureErrors:
    def test_the_base_error_is_an_engine_error_that_fails(self) -> None:
        assert issubclass(SECaptureError, SEError)
        assert SECaptureError.EXIT_CODE is ExitCode.FAILURE

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_subclasses_the_capture_base(self, error: Type[SECaptureError], code: ExitCode) -> None:
        assert issubclass(error, SECaptureError)

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_has_its_exit_code(self, error: Type[SECaptureError], code: ExitCode) -> None:
        assert error.EXIT_CODE is code
        assert error("A cause.", "An action.").exit_code is code

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error: Type[SECaptureError], code: ExitCode) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."
        assert raised.message == "The cause.\nThe action."

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_can_be_caught_as_a_capture_error(self, error: Type[SECaptureError], code: ExitCode) -> None:
        with pytest.raises(SECaptureError):
            raise error("The cause.", "The action.")

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names = [error.__name__ for error, _ in ERRORS] + ["SECaptureError"]
        assert package.__all__ == sorted(names)
        for name in names:
            assert getattr(package, name).__name__ == name
