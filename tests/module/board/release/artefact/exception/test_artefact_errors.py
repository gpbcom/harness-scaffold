from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.release.artefact import exception as artefact_exception
from hscaffold.module.board.release.artefact.exception import (
    SEArtefactError,
    SEArtefactFileMissingError,
    SEArtefactMetadataUnreadableError,
    SEArtefactPackMissingError,
    SEArtefactVersionMismatchError,
)

EXPECTED_CODES = [
    (SEArtefactFileMissingError, ExitCode.FAILURE),
    (SEArtefactMetadataUnreadableError, ExitCode.FAILURE),
    (SEArtefactPackMissingError, ExitCode.USAGE),
    (SEArtefactVersionMismatchError, ExitCode.FAILURE),
]


class TestArtefactErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SEArtefactError, SEError)
        assert SEArtefactError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [item[0] for item in EXPECTED_CODES])
    def test_every_artefact_error_is_an_artefact_error(self, error_class: Type[SEArtefactError]) -> None:
        assert issubclass(error_class, SEArtefactError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_artefact_error_has_its_exit_code(self, error_class: Type[SEArtefactError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [SEArtefactError] + [item[0] for item in EXPECTED_CODES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEArtefactError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_exports_are_sorted(self) -> None:
        assert artefact_exception.__all__ == sorted(artefact_exception.__all__)

    def test_every_error_is_exported(self) -> None:
        expected = {"SEArtefactError"} | {item[0].__name__ for item in EXPECTED_CODES}

        assert set(artefact_exception.__all__) == expected
