from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.layer import exception as layer_exceptions
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseMissingError,
    SEPackLayerBaseRangeError,
    SEPackLayerChangeError,
    SEPackLayerControlError,
    SEPackLayerError,
    SEPackLayerLoopError,
    SEPackLayerTooDeepError,
    SEPackLayerUnreadableError,
)

SUBCLASSES: List[Type[SEPackLayerError]] = [
    SEPackLayerBaseMissingError,
    SEPackLayerBaseRangeError,
    SEPackLayerChangeError,
    SEPackLayerControlError,
    SEPackLayerLoopError,
    SEPackLayerTooDeepError,
    SEPackLayerUnreadableError,
]
ALL_ERRORS: List[Type[SEPackLayerError]] = [SEPackLayerError, *SUBCLASSES]


class TestPackLayerErrors:
    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_exported_by_the_package(self, error_type: Type[SEPackLayerError]) -> None:
        assert error_type.__name__ in layer_exceptions.__all__
        assert getattr(layer_exceptions, error_type.__name__) is error_type

    def test_the_exports_are_sorted(self) -> None:
        assert list(layer_exceptions.__all__) == sorted(layer_exceptions.__all__)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SEPackLayerError, SEError)

    @pytest.mark.parametrize("error_type", SUBCLASSES)
    def test_each_error_is_a_pack_layer_error(self, error_type: Type[SEPackLayerError]) -> None:
        assert issubclass(error_type, SEPackLayerError)
        assert error_type is not SEPackLayerError

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SEPackLayerError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action_one_per_line(self, error_type: Type[SEPackLayerError]) -> None:
        error = error_type("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
        assert error.message == "The cause.\nThe action."

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_can_be_caught_as_a_pack_layer_error(self, error_type: Type[SEPackLayerError]) -> None:
        with pytest.raises(SEPackLayerError):
            raise error_type("The cause.", "The action.")
