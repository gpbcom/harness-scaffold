from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.override import exception as propose_exceptions
from hscaffold.module.lifecycle.override.exception import (
    SEProposeControlError,
    SEProposeError,
    SEProposeLockedError,
    SEProposeNotExtendedError,
    SEProposePathError,
    SEProposePublishError,
    SEProposeScanError,
    SEProposeUnreadableError,
)

ERRORS: List[Type[SEProposeError]] = [
    SEProposeControlError,
    SEProposeError,
    SEProposeLockedError,
    SEProposeNotExtendedError,
    SEProposePathError,
    SEProposePublishError,
    SEProposeScanError,
    SEProposeUnreadableError,
]


class TestProposeErrors:
    def test_the_package_exports_the_eight_names_sorted(self) -> None:
        assert propose_exceptions.__all__ == [error_class.__name__ for error_class in ERRORS]

    def test_the_family_base_is_an_error_of_the_engine(self) -> None:
        assert issubclass(SEProposeError, SEError)

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_derives_from_the_family_base_and_fails_the_command(
        self, error_class: Type[SEProposeError]
    ) -> None:
        assert issubclass(error_class, SEProposeError)
        assert error_class("The cause.", "The action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error_class: Type[SEProposeError]) -> None:
        error = error_class("The cause.", "The action.")
        assert (error.cause, error.action) == ("The cause.", "The action.")
