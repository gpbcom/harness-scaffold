from __future__ import annotations

from typing import List, Tuple, Type

import pytest

import hscaffold.module.spec.screenshot.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError
from hscaffold.module.spec.screenshot.exception import (
    SESpecScreenshotError,
    SESpecScreenshotManifestUnreadable,
    SESpecScreenshotMockupMissing,
    SESpecScreenshotUnwritable,
)

ERRORS: List[Tuple[Type[SESpecScreenshotError], ExitCode]] = [
    (SESpecScreenshotManifestUnreadable, ExitCode.FAILURE),
    (SESpecScreenshotMockupMissing, ExitCode.FAILURE),
    (SESpecScreenshotUnwritable, ExitCode.FAILURE),
]


class TestSpecScreenshotErrors:
    def test_the_base_error_is_a_spec_error_that_fails(self) -> None:
        assert issubclass(SESpecScreenshotError, SESpecError)
        assert issubclass(SESpecScreenshotError, SEError)
        assert SESpecScreenshotError.EXIT_CODE is ExitCode.FAILURE

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_subclasses_the_screenshot_base(
        self, error: Type[SESpecScreenshotError], code: ExitCode
    ) -> None:
        assert issubclass(error, SESpecScreenshotError)

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_has_its_exit_code(self, error: Type[SESpecScreenshotError], code: ExitCode) -> None:
        assert error.EXIT_CODE is code
        assert error("A cause.", "An action.").exit_code is code

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error: Type[SESpecScreenshotError], code: ExitCode
    ) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_can_be_caught_as_a_screenshot_error(
        self, error: Type[SESpecScreenshotError], code: ExitCode
    ) -> None:
        with pytest.raises(SESpecScreenshotError):
            raise error("The cause.", "The action.")

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names = [error.__name__ for error, _ in ERRORS] + ["SESpecScreenshotError"]
        assert package.__all__ == sorted(names)
        for name in names:
            assert getattr(package, name).__name__ == name
