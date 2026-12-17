from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError, SEException, SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode


class TestBaseExceptions:
    @pytest.mark.parametrize(
        ("exception_class", "expected"),
        [
            (SEException, ExitCode.FAILURE),
            (SEError, ExitCode.FAILURE),
            (SEInvalidModelException, ExitCode.USAGE),
        ],
    )
    def test_each_root_has_its_exit_code(self, exception_class: Type[SEException], expected: ExitCode) -> None:
        assert exception_class.EXIT_CODE is expected

    @pytest.mark.parametrize("exception_class", [SEError, SEInvalidModelException])
    def test_the_other_roots_subclass_se_exception(self, exception_class: Type[SEException]) -> None:
        assert issubclass(exception_class, SEException)

    def test_cause_and_action_are_stored_stripped(self) -> None:
        error = SEException("  The file is missing.  \n", "\tCreate it.  ")
        assert (error.cause, error.action) == ("The file is missing.", "Create it.")

    def test_message_is_the_cause_then_the_action_on_two_lines(self) -> None:
        error = SEException("The file is missing.", "Create it.")
        assert error.message == "The file is missing.\nCreate it."
        assert not error.message.endswith("\n")

    def test_str_and_args_carry_the_message(self) -> None:
        error = SEException("The file is missing.", "Create it.")
        assert str(error) == error.message
        assert error.args == (error.message,)

    @pytest.mark.parametrize(
        ("exception_class", "expected"),
        [
            (SEException, ExitCode.FAILURE),
            (SEError, ExitCode.FAILURE),
            (SEInvalidModelException, ExitCode.USAGE),
        ],
    )
    def test_exit_code_returns_the_class_exit_code(
        self, exception_class: Type[SEException], expected: ExitCode
    ) -> None:
        assert exception_class("A cause.", "An action.").exit_code is expected

    def test_a_subclass_that_sets_exit_code_reports_it(self) -> None:
        stand_in = type("SEUsageStandIn", (SEException,), {"EXIT_CODE": ExitCode.USAGE})
        assert stand_in("A cause.", "An action.").exit_code is ExitCode.USAGE

    @pytest.mark.parametrize("exception_class", [SEException, SEError, SEInvalidModelException])
    def test_each_root_can_be_raised_and_caught_as_se_exception(self, exception_class: Type[SEException]) -> None:
        with pytest.raises(exception_class) as caught:
            raise exception_class("A cause.", "An action.")
        assert isinstance(caught.value, SEException)
