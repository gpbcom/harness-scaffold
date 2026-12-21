from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.wording.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.wording.exception import SEWordingCatalogUnreadable, SEWordingError

ERRORS: List[Type[SEWordingError]] = [SEWordingCatalogUnreadable]


class TestWordingErrors:
    def test_the_base_error_is_a_framework_error(self) -> None:
        assert issubclass(SEWordingError, SEError)

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_a_wording_error(self, error: Type[SEWordingError]) -> None:
        assert issubclass(error, SEWordingError)

    def test_the_base_error_exits_with_the_failure_code(self) -> None:
        assert SEWordingError.EXIT_CODE is ExitCode.FAILURE
        assert SEWordingError("A cause.", "An action.").exit_code is ExitCode.FAILURE

    def test_an_unreadable_catalogue_exits_with_the_usage_code(self) -> None:
        assert SEWordingCatalogUnreadable.EXIT_CODE is ExitCode.USAGE
        assert SEWordingCatalogUnreadable("A cause.", "An action.").exit_code is ExitCode.USAGE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_can_be_caught_as_a_wording_error(self, error: Type[SEWordingError]) -> None:
        with pytest.raises(SEWordingError):
            raise error("The cause.", "The action.")

    def test_the_package_exports_every_error_sorted(self) -> None:
        assert package.__all__ == sorted(package.__all__)
        assert set(package.__all__) == {"SEWordingCatalogUnreadable", "SEWordingError"}
