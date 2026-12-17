from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup import exception as setup_exceptions
from hscaffold.module.setup.exception import (
    SESetupError,
    SESetupFolderAlreadySetUpError,
    SESetupFolderHoldsProjectError,
    SESetupFolderUnwritableError,
    SESetupGitMissingError,
    SESetupInterviewAnswerInvalidError,
    SESetupNoAiToolError,
    SESetupNoPackError,
    SESetupNoTerminalError,
    SESetupStepUnboundError,
    SESetupToolchainUnknownError,
)

CASES: List[Tuple[Type[SESetupError], ExitCode]] = [
    (SESetupError, ExitCode.FAILURE),
    (SESetupFolderAlreadySetUpError, ExitCode.FAILURE),
    (SESetupFolderHoldsProjectError, ExitCode.FAILURE),
    (SESetupFolderUnwritableError, ExitCode.FAILURE),
    (SESetupGitMissingError, ExitCode.FAILURE),
    (SESetupInterviewAnswerInvalidError, ExitCode.USAGE),
    (SESetupNoAiToolError, ExitCode.FAILURE),
    (SESetupNoPackError, ExitCode.FAILURE),
    (SESetupNoTerminalError, ExitCode.USAGE),
    (SESetupStepUnboundError, ExitCode.FAILURE),
    (SESetupToolchainUnknownError, ExitCode.USAGE),
]
NAMES: List[str] = [error_class.__name__ for error_class, _ in CASES]


class TestSetupErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(setup_exceptions, name)

    def test_the_package_exports_its_names_sorted(self) -> None:
        for name in NAMES:
            assert name in setup_exceptions.__all__
        assert setup_exceptions.__all__ == sorted(setup_exceptions.__all__)

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SESetupError, SEError)

    @pytest.mark.parametrize(("error_class", "exit_code"), CASES)
    def test_each_error_derives_from_the_family_base(
        self, error_class: Type[SESetupError], exit_code: ExitCode
    ) -> None:
        assert issubclass(error_class, SESetupError)

    @pytest.mark.parametrize(("error_class", "exit_code"), CASES)
    def test_each_error_has_its_exit_code(self, error_class: Type[SESetupError], exit_code: ExitCode) -> None:
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause.", "action.").exit_code == exit_code

    @pytest.mark.parametrize(("error_class", "exit_code"), CASES)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error_class: Type[SESetupError], exit_code: ExitCode
    ) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
        assert "The cause." in str(error)
        assert "The action." in str(error)
