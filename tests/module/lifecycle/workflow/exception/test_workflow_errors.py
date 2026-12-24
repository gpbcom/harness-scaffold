from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.exception import SELifecycleError
from hscaffold.module.lifecycle.workflow import exception as workflow_exceptions
from hscaffold.module.lifecycle.workflow.exception import (
    SEWorkflowAmbiguousPack,
    SEWorkflowError,
    SEWorkflowNoPrevious,
    SEWorkflowNotPinned,
    SEWorkflowPackExists,
    SEWorkflowSnapshotFailed,
)

NAMES: List[str] = [
    "SEWorkflowAmbiguousPack",
    "SEWorkflowError",
    "SEWorkflowNoPrevious",
    "SEWorkflowNotPinned",
    "SEWorkflowPackExists",
    "SEWorkflowSnapshotFailed",
]
EXIT_CODES: List[Tuple[Type[SEWorkflowError], ExitCode]] = [
    (SEWorkflowError, ExitCode.FAILURE),
    (SEWorkflowAmbiguousPack, ExitCode.USAGE),
    (SEWorkflowNoPrevious, ExitCode.USAGE),
    (SEWorkflowNotPinned, ExitCode.USAGE),
    (SEWorkflowPackExists, ExitCode.FAILURE),
    (SEWorkflowSnapshotFailed, ExitCode.FAILURE),
]


class TestWorkflowErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(workflow_exceptions, name)

    def test_the_package_exports_the_six_names_sorted(self) -> None:
        assert workflow_exceptions.__all__ == NAMES
        assert workflow_exceptions.__all__ == sorted(workflow_exceptions.__all__)

    def test_the_base_error_subclasses_the_lifecycle_error(self) -> None:
        assert issubclass(SEWorkflowError, SELifecycleError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_derives_from_the_family_base_and_has_its_exit_code(
        self, error_class: Type[SEWorkflowError], exit_code: ExitCode
    ) -> None:
        assert issubclass(error_class, SEWorkflowError)
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause.", "action.").exit_code == exit_code

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error_class: Type[SEWorkflowError], exit_code: ExitCode
    ) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
