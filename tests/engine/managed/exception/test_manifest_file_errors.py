from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed import exception as managed_exceptions
from hscaffold.engine.managed.exception import (
    SEManifestFileError,
    SEManifestFileMissing,
    SEManifestFileUnparsable,
    SEManifestFileUnreadable,
    SEManifestFileUnwritable,
)

ALL_ERRORS: List[Type[SEManifestFileError]] = [
    SEManifestFileMissing,
    SEManifestFileUnparsable,
    SEManifestFileUnreadable,
    SEManifestFileUnwritable,
]


class TestManifestFileErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEManifestFileError, SEError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_belongs_to_the_family(self, error_class: Type[SEManifestFileError]) -> None:
        assert issubclass(error_class, SEManifestFileError)

    @pytest.mark.parametrize("error_class", [SEManifestFileError, *ALL_ERRORS])
    def test_each_error_exits_with_failure(self, error_class: Type[SEManifestFileError]) -> None:
        assert error_class("cause.", "action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEManifestFileError, *ALL_ERRORS])
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEManifestFileError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.message == "The cause.\nThe action."

    def test_the_package_exports_its_names_sorted(self) -> None:
        assert managed_exceptions.__all__ == sorted(managed_exceptions.__all__)
        assert "SEManifestFileError" in managed_exceptions.__all__
