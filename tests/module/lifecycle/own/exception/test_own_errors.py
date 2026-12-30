from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.exception import SELifecycleError
from hscaffold.module.lifecycle.own import exception as own_exceptions
from hscaffold.module.lifecycle.own.exception import (
    SEOwnClashUnmovable,
    SEOwnError,
    SEOwnNotInstalled,
    SEOwnPathGenerated,
    SEOwnPathInvalid,
    SEOwnPathMissing,
    SEOwnPathNotInToolFolder,
    SEOwnPathNotOwned,
)

NAMES: List[str] = [
    "SEOwnClashUnmovable",
    "SEOwnError",
    "SEOwnNotInstalled",
    "SEOwnPathGenerated",
    "SEOwnPathInvalid",
    "SEOwnPathMissing",
    "SEOwnPathNotInToolFolder",
    "SEOwnPathNotOwned",
]
EXIT_CODES: List[Tuple[Type[SEOwnError], ExitCode]] = [
    (SEOwnError, ExitCode.USAGE),
    (SEOwnClashUnmovable, ExitCode.FAILURE),
    (SEOwnNotInstalled, ExitCode.USAGE),
    (SEOwnPathGenerated, ExitCode.USAGE),
    (SEOwnPathInvalid, ExitCode.USAGE),
    (SEOwnPathMissing, ExitCode.USAGE),
    (SEOwnPathNotInToolFolder, ExitCode.USAGE),
    (SEOwnPathNotOwned, ExitCode.USAGE),
]


class TestOwnErrors:
    def test_the_package_exports_the_eight_names_sorted(self) -> None:
        assert own_exceptions.__all__ == NAMES

    def test_the_base_error_is_a_lifecycle_error(self) -> None:
        assert issubclass(SEOwnError, SELifecycleError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_derives_from_the_family_base_and_has_its_exit_code(
        self, error_class: Type[SEOwnError], exit_code: ExitCode
    ) -> None:
        assert issubclass(error_class, SEOwnError)
        assert issubclass(error_class, SELifecycleError)
        assert error_class("The cause.", "The action.").exit_code == exit_code

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error_class: Type[SEOwnError], exit_code: ExitCode
    ) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
