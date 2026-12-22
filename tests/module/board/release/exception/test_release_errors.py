from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.release import exception as release_exception
from hscaffold.module.board.release.exception import (
    SEReleaseBranchNotPushed,
    SEReleaseCredentialMissing,
    SEReleaseError,
    SEReleaseReportMissing,
    SEReleaseReserved,
    SEReleaseSuiteFailed,
    SEReleaseVersionRefused,
    SEReleaseWorkflowRefused,
)

EXPECTED_CODES = [
    (SEReleaseBranchNotPushed, ExitCode.FAILURE),
    (SEReleaseCredentialMissing, ExitCode.FAILURE),
    (SEReleaseReportMissing, ExitCode.FAILURE),
    (SEReleaseReserved, ExitCode.FAILURE),
    (SEReleaseSuiteFailed, ExitCode.FAILURE),
    (SEReleaseVersionRefused, ExitCode.USAGE),
    (SEReleaseWorkflowRefused, ExitCode.FAILURE),
]


class TestReleaseErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SEReleaseError, SEError)
        assert SEReleaseError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [item[0] for item in EXPECTED_CODES])
    def test_every_release_error_is_a_release_error(self, error_class: Type[SEReleaseError]) -> None:
        assert issubclass(error_class, SEReleaseError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_release_error_has_its_exit_code(self, error_class: Type[SEReleaseError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [SEReleaseError] + [item[0] for item in EXPECTED_CODES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEReleaseError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_exports_are_sorted(self) -> None:
        assert release_exception.__all__ == sorted(release_exception.__all__)

    def test_every_error_is_exported(self) -> None:
        expected = {"SEReleaseError"} | {item[0].__name__ for item in EXPECTED_CODES}

        assert set(release_exception.__all__) == expected
