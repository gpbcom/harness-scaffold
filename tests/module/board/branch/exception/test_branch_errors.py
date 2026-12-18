from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.branch.exception import (
    SEBranchBackupFailed,
    SEBranchBaseMissing,
    SEBranchError,
    SEBranchRepositoryMissing,
)

EXPECTED_CODES = [
    (SEBranchBackupFailed, ExitCode.FAILURE),
    (SEBranchBaseMissing, ExitCode.FAILURE),
    (SEBranchRepositoryMissing, ExitCode.FAILURE),
]


class TestBranchErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SEBranchError, SEError)
        assert SEBranchError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [item[0] for item in EXPECTED_CODES])
    def test_every_branch_error_is_a_branch_error(self, error_class: Type[SEBranchError]) -> None:
        assert issubclass(error_class, SEBranchError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_branch_error_has_its_exit_code(self, error_class: Type[SEBranchError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [SEBranchError] + [item[0] for item in EXPECTED_CODES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBranchError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
