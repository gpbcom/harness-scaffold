from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source import exception as source_exceptions
from hscaffold.extension.registry.source.exception import (
    SEPackSourceBaseError,
    SEPackSourceClashError,
    SEPackSourceContentError,
    SEPackSourceCredentialError,
    SEPackSourceEngineRangeError,
    SEPackSourceError,
    SEPackSourceIndexError,
    SEPackSourceIndexMissingError,
    SEPackSourceIndexNameError,
    SEPackSourceIndexUnsignedError,
    SEPackSourceLayoutError,
    SEPackSourceLockError,
    SEPackSourceManifestError,
    SEPackSourceNotNeutralError,
    SEPackSourceReadError,
    SEPackSourceSignatureError,
    SEPackSourceUnreachableError,
    SEPackSourceUnsignedError,
    SEPackSourceWithdrawnError,
    SEPackSourceWriteError,
)

NAMES: List[str] = [
    "SEPackSourceBaseError",
    "SEPackSourceClashError",
    "SEPackSourceContentError",
    "SEPackSourceCredentialError",
    "SEPackSourceEngineRangeError",
    "SEPackSourceError",
    "SEPackSourceIndexError",
    "SEPackSourceIndexMissingError",
    "SEPackSourceIndexNameError",
    "SEPackSourceIndexUnsignedError",
    "SEPackSourceLayoutError",
    "SEPackSourceLockError",
    "SEPackSourceManifestError",
    "SEPackSourceNotNeutralError",
    "SEPackSourceReadError",
    "SEPackSourceSignatureError",
    "SEPackSourceUnreachableError",
    "SEPackSourceUnsignedError",
    "SEPackSourceWithdrawnError",
    "SEPackSourceWriteError",
]
FAMILY: List[Type[SEPackSourceError]] = [
    SEPackSourceBaseError,
    SEPackSourceClashError,
    SEPackSourceContentError,
    SEPackSourceCredentialError,
    SEPackSourceEngineRangeError,
    SEPackSourceIndexError,
    SEPackSourceIndexMissingError,
    SEPackSourceIndexNameError,
    SEPackSourceIndexUnsignedError,
    SEPackSourceLayoutError,
    SEPackSourceLockError,
    SEPackSourceManifestError,
    SEPackSourceNotNeutralError,
    SEPackSourceReadError,
    SEPackSourceSignatureError,
    SEPackSourceUnreachableError,
    SEPackSourceUnsignedError,
    SEPackSourceWithdrawnError,
    SEPackSourceWriteError,
]


class TestPackSourceErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(source_exceptions, name)

    def test_the_package_exports_every_error_sorted(self) -> None:
        assert source_exceptions.__all__ == NAMES
        assert source_exceptions.__all__ == sorted(source_exceptions.__all__)

    def test_the_family_base_is_an_engine_error(self) -> None:
        assert issubclass(SEPackSourceError, SEError)

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_each_error_is_a_direct_subclass_of_the_family_base(self, error_class: Type[SEPackSourceError]) -> None:
        assert error_class.__bases__ == (SEPackSourceError,)

    @pytest.mark.parametrize("error_class", [SEPackSourceError, *FAMILY])
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SEPackSourceError]) -> None:
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE
        assert int(ExitCode.FAILURE) == 1

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_each_error_keeps_its_cause_and_its_action(self, error_class: Type[SEPackSourceError]) -> None:
        error = error_class("The cause.", "The action.")

        assert (error.cause, error.action) == ("The cause.", "The action.")
