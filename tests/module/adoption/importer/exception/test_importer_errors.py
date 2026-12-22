from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception.adoption_errors import SEAdoptionError
from hscaffold.module.adoption.importer import exception as exception_package
from hscaffold.module.adoption.importer.exception.importer_errors import (
    SEImporterError,
    SEImporterLayoutUnknown,
    SEImporterMapUnreadable,
    SEImporterPageUnwritable,
    SEImporterSourceUnreadable,
    SEImporterSpecsMissing,
)

ALL_ERRORS: List[Type[SEImporterError]] = [
    SEImporterError,
    SEImporterLayoutUnknown,
    SEImporterMapUnreadable,
    SEImporterPageUnwritable,
    SEImporterSourceUnreadable,
    SEImporterSpecsMissing,
]

FAILURE_ERRORS: List[Type[SEImporterError]] = [
    SEImporterError,
    SEImporterMapUnreadable,
    SEImporterPageUnwritable,
    SEImporterSourceUnreadable,
    SEImporterSpecsMissing,
]


class TestImporterErrors:
    def test_the_base_error_subclasses_the_adoption_error(self) -> None:
        assert issubclass(SEImporterError, SEAdoptionError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_subclasses_the_importer_error(self, error_class: Type[SEImporterError]) -> None:
        assert issubclass(error_class, SEImporterError)

    @pytest.mark.parametrize("error_class", FAILURE_ERRORS)
    def test_each_error_but_the_layout_one_exits_with_the_failure_code(
        self, error_class: Type[SEImporterError]
    ) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE

    def test_an_unknown_layout_exits_with_the_usage_code(self) -> None:
        assert SEImporterLayoutUnknown.EXIT_CODE == ExitCode.USAGE
        assert SEImporterLayoutUnknown("cause", "action").exit_code == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_builds_its_message_from_its_cause_and_action(self, error_class: Type[SEImporterError]) -> None:
        error = error_class("The folder is missing.", "Pass a project root.")
        assert error.message == "The folder is missing.\nPass a project root."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_can_be_raised_and_caught_as_the_adoption_error(self, error_class: Type[SEImporterError]) -> None:
        with pytest.raises(SEAdoptionError):
            raise error_class("cause", "action")

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_package_re_exports_each_error(self, error_class: Type[SEImporterError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    def test_the_package_lists_the_six_errors_in_a_sorted_all(self) -> None:
        assert exception_package.__all__ == sorted(error_class.__name__ for error_class in ALL_ERRORS)
