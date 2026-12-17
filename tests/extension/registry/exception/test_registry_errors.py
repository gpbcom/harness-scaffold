from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry import exception as registry_exceptions
from hscaffold.extension.registry.exception import (
    SERegistryContractError,
    SERegistryDuplicateNameError,
    SERegistryError,
    SERegistryImportError,
    SERegistryUnknownNameError,
)

NAMES: List[str] = [
    "SERegistryContractError",
    "SERegistryDuplicateNameError",
    "SERegistryError",
    "SERegistryImportError",
    "SERegistryUnknownNameError",
]
ALL_ERRORS: List[Type[SERegistryError]] = [
    SERegistryContractError,
    SERegistryDuplicateNameError,
    SERegistryError,
    SERegistryImportError,
    SERegistryUnknownNameError,
]
FAILURE_ERRORS: List[Type[SERegistryError]] = [
    SERegistryContractError,
    SERegistryDuplicateNameError,
    SERegistryError,
    SERegistryImportError,
]


class TestRegistryErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(registry_exceptions, name)

    def test_the_package_exports_the_five_names_sorted(self) -> None:
        assert registry_exceptions.__all__ == NAMES
        assert registry_exceptions.__all__ == sorted(registry_exceptions.__all__)

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SERegistryError, SEError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_subclasses_the_registry_error(self, error_class: Type[SERegistryError]) -> None:
        assert issubclass(error_class, SERegistryError)

    def test_an_unknown_name_exits_with_the_usage_code(self) -> None:
        assert SERegistryUnknownNameError("cause", "action").exit_code == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", FAILURE_ERRORS)
    def test_the_other_errors_exit_with_the_failure_code(self, error_class: Type[SERegistryError]) -> None:
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_keeps_its_cause_and_action_and_builds_its_message(
        self, error_class: Type[SERegistryError]
    ) -> None:
        error = error_class("The pack failed.", "Reinstall it.")
        assert error.cause == "The pack failed."
        assert error.action == "Reinstall it."
        assert error.message == "The pack failed.\nReinstall it."
