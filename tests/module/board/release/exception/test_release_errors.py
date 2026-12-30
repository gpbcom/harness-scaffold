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

# Looked up by name in each test, so that a missing class fails its own cases and not the collection of the file.
ARTEFACT_AND_STEP_CODES = [
    ("SEReleaseBuildFailed", ExitCode.FAILURE),
    ("SEReleaseNotReached", ExitCode.FAILURE),
    ("SEReleaseOutOfOrder", ExitCode.USAGE),
    ("SEReleasePublicationFailed", ExitCode.FAILURE),
    ("SEReleasePublicationRefused", ExitCode.FAILURE),
    ("SEReleaseSecretMissing", ExitCode.FAILURE),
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

    @pytest.mark.parametrize(("name", "code"), ARTEFACT_AND_STEP_CODES)
    def test_every_artefact_and_step_error_is_a_release_error_with_its_exit_code(
        self, name: str, code: ExitCode
    ) -> None:
        error_class: Type[SEReleaseError] = getattr(release_exception, name)

        assert issubclass(error_class, SEReleaseError)
        assert error_class.__dict__["EXIT_CODE"] == code

    @pytest.mark.parametrize("name", [item[0] for item in ARTEFACT_AND_STEP_CODES])
    def test_an_artefact_or_step_error_keeps_its_message_and_its_action(self, name: str) -> None:
        error_class: Type[SEReleaseError] = getattr(release_exception, name)

        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
        assert str(error) == "The cause.\nThe action."

    def test_the_exports_are_sorted(self) -> None:
        assert release_exception.__all__ == sorted(release_exception.__all__)

    def test_every_error_is_exported(self) -> None:
        expected = {"SEReleaseError"} | {item[0].__name__ for item in EXPECTED_CODES}
        expected |= {item[0] for item in ARTEFACT_AND_STEP_CODES}

        assert set(release_exception.__all__) == expected
