from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.glossary.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.glossary.exception import SEGlossaryError, SEGlossaryUnreadable

ERRORS: List[Type[SEGlossaryError]] = [SEGlossaryError, SEGlossaryUnreadable]


class TestGlossaryErrors:
    def test_the_unreadable_error_is_a_glossary_error_and_an_error(self) -> None:
        assert issubclass(SEGlossaryUnreadable, SEGlossaryError)
        assert issubclass(SEGlossaryError, SEError)

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_exits_with_the_failure_code(self, error: Type[SEGlossaryError]) -> None:
        assert error.EXIT_CODE is ExitCode.FAILURE
        assert error("A cause.", "An action.").exit_code is ExitCode.FAILURE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error: Type[SEGlossaryError]) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."
        assert raised.message == "The cause.\nThe action."

    def test_an_unreadable_glossary_is_caught_as_a_glossary_error(self) -> None:
        with pytest.raises(SEGlossaryError):
            raise SEGlossaryUnreadable("The cause.", "The action.")

    def test_the_package_exports_its_errors_sorted(self) -> None:
        assert package.__all__ == sorted(package.__all__)
        assert set(package.__all__) == {"SEGlossaryError", "SEGlossaryUnreadable"}
