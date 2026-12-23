from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.data.model.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.data.model.exception import (
    SEDataModelAgentFailed,
    SEDataModelError,
    SEDataModelNotConfirmed,
    SEDataModelPageRefused,
)
from hscaffold.module.spec.exception import SESpecError

ERRORS: List[Type[SEDataModelError]] = [SEDataModelAgentFailed, SEDataModelNotConfirmed, SEDataModelPageRefused]


class TestDataModelErrors:
    def test_the_base_error_is_a_spec_error_that_fails(self) -> None:
        assert issubclass(SEDataModelError, SESpecError)
        assert issubclass(SEDataModelError, SEError)
        assert SEDataModelError.EXIT_CODE is ExitCode.FAILURE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_subclasses_the_data_model_base_and_the_spec_error(self, error: Type[SEDataModelError]) -> None:
        assert issubclass(error, SEDataModelError)
        assert issubclass(error, SESpecError)

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_has_its_exit_code(self, error: Type[SEDataModelError]) -> None:
        assert error.EXIT_CODE is ExitCode.FAILURE
        assert error("A cause.", "An action.").exit_code is ExitCode.FAILURE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error: Type[SEDataModelError]) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_can_be_caught_as_a_data_model_error(self, error: Type[SEDataModelError]) -> None:
        with pytest.raises(SEDataModelError):
            raise error("The cause.", "The action.")

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names = [error.__name__ for error in ERRORS] + ["SEDataModelError"]
        assert package.__all__ == sorted(names)
        for name in names:
            assert getattr(package, name).__name__ == name
