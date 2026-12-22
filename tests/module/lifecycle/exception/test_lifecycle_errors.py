from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle import exception as lifecycle_exceptions
from hscaffold.module.lifecycle.exception import (
    SELifecycleAccountMismatch,
    SELifecycleBackupFailed,
    SELifecycleConfigRefused,
    SELifecycleDogfoodingOff,
    SELifecycleError,
    SELifecycleManifestUnreadable,
    SELifecyclePathOutsideScope,
    SELifecyclePersonUnknown,
    SELifecycleScopeMissing,
    SELifecycleTeamMissing,
)

NAMES: List[str] = [
    "SELifecycleAccountMismatch",
    "SELifecycleBackupFailed",
    "SELifecycleConfigRefused",
    "SELifecycleDogfoodingOff",
    "SELifecycleError",
    "SELifecycleManifestUnreadable",
    "SELifecyclePathOutsideScope",
    "SELifecyclePersonUnknown",
    "SELifecycleScopeMissing",
    "SELifecycleTeamMissing",
]
EXIT_CODES: List[Tuple[Type[SELifecycleError], ExitCode]] = [
    (SELifecycleError, ExitCode.FAILURE),
    (SELifecycleAccountMismatch, ExitCode.USAGE),
    (SELifecycleBackupFailed, ExitCode.FAILURE),
    (SELifecycleConfigRefused, ExitCode.USAGE),
    (SELifecycleDogfoodingOff, ExitCode.FAILURE),
    (SELifecycleManifestUnreadable, ExitCode.FAILURE),
    (SELifecyclePathOutsideScope, ExitCode.FAILURE),
    (SELifecyclePersonUnknown, ExitCode.USAGE),
    (SELifecycleScopeMissing, ExitCode.USAGE),
    (SELifecycleTeamMissing, ExitCode.USAGE),
]


class TestLifecycleErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(lifecycle_exceptions, name)

    def test_the_package_exports_the_ten_names_sorted(self) -> None:
        assert lifecycle_exceptions.__all__ == NAMES
        assert lifecycle_exceptions.__all__ == sorted(lifecycle_exceptions.__all__)

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SELifecycleError, SEError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_derives_from_the_family_base_and_has_its_exit_code(
        self, error_class: Type[SELifecycleError], exit_code: ExitCode
    ) -> None:
        assert issubclass(error_class, SELifecycleError)
        assert error_class("cause.", "action.").exit_code == exit_code

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error_class: Type[SELifecycleError], exit_code: ExitCode
    ) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
