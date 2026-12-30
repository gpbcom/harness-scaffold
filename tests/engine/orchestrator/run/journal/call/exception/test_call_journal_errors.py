from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.journal.call import exception as journal_exceptions
from hscaffold.engine.orchestrator.run.journal.call.exception import (
    SECallJournalError,
    SECallJournalUnreadable,
    SECallJournalUnwritable,
)

ALL_ERRORS: List[Type[SECallJournalError]] = [SECallJournalError, SECallJournalUnreadable, SECallJournalUnwritable]


class TestCallJournalErrors:
    def test_the_package_exports_exactly_its_errors(self) -> None:
        assert journal_exceptions.__all__ == [error_type.__name__ for error_type in ALL_ERRORS]

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SECallJournalError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SECallJournalError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_caught_as_a_journal_error(self, error_type: Type[SECallJournalError]) -> None:
        with pytest.raises(SECallJournalError) as caught:
            raise error_type("The cause.", "The action.")
        assert caught.value.message == "The cause.\nThe action."
