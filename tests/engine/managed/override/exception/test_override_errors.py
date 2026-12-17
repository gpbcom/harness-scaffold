from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.override import exception as override_exceptions
from hscaffold.engine.managed.override.exception import SEOverrideError, SEOverrideInvalid

NAMES: List[str] = ["SEOverrideError", "SEOverrideInvalid"]
ALL_ERRORS: List[Type[SEOverrideError]] = [SEOverrideError, SEOverrideInvalid]


class TestOverrideErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_exported_by_the_package(self, name: str) -> None:
        assert name in override_exceptions.__all__
        assert hasattr(override_exceptions, name)

    def test_the_exports_are_sorted(self) -> None:
        assert list(override_exceptions.__all__) == sorted(override_exceptions.__all__)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SEOverrideError, SEError)

    def test_an_invalid_override_is_an_override_error(self) -> None:
        assert issubclass(SEOverrideInvalid, SEOverrideError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SEOverrideError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action_one_per_line(self, error_type: Type[SEOverrideError]) -> None:
        error = error_type("The cause.", "The action.")
        assert error.message == "The cause.\nThe action."
        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_an_invalid_override_can_be_caught_as_an_override_error(self) -> None:
        with pytest.raises(SEOverrideError):
            raise SEOverrideInvalid("cause.", "action.")
