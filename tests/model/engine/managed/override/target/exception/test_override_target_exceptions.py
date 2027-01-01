from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.override.target import exception as target_exceptions
from hscaffold.model.engine.managed.override.target.exception import (
    SEInvalidOverrideTargetException,
    SEOverrideTargetInvalidLayers,
    SEOverrideTargetInvalidPath,
)


class TestOverrideTargetExceptions:
    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidOverrideTargetException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SEOverrideTargetInvalidLayers, SEOverrideTargetInvalidPath])
    def test_each_field_exception_is_an_invalid_override_target_exception(
        self, exception: Type[SEInvalidOverrideTargetException]
    ) -> None:
        assert issubclass(exception, SEInvalidOverrideTargetException)

    def test_the_package_exports_the_three_sorted(self) -> None:
        assert target_exceptions.__all__ == [
            "SEInvalidOverrideTargetException",
            "SEOverrideTargetInvalidLayers",
            "SEOverrideTargetInvalidPath",
        ]
