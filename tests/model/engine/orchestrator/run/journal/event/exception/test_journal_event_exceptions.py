from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.orchestrator.run.journal.event import exception as journal_event_exceptions
from hscaffold.model.engine.orchestrator.run.journal.event.exception import (
    SEInvalidJournalEventException,
    SEJournalEventInvalidBy,
    SEJournalEventInvalidKind,
    SEJournalEventInvalidPid,
    SEJournalEventInvalidReason,
    SEJournalEventInvalidTask,
    SEJournalEventInvalidTime,
    SEJournalEventInvalidWaited,
)


class TestJournalEventExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidJournalEventException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception_class",
        [
            SEJournalEventInvalidBy,
            SEJournalEventInvalidKind,
            SEJournalEventInvalidPid,
            SEJournalEventInvalidReason,
            SEJournalEventInvalidTask,
            SEJournalEventInvalidTime,
            SEJournalEventInvalidWaited,
        ],
    )
    def test_each_exception_is_an_invalid_journal_event(
        self, exception_class: Type[SEInvalidJournalEventException]
    ) -> None:
        error = exception_class("A cause.", "An action.")

        assert isinstance(error, SEInvalidJournalEventException)
        assert error.message == "A cause.\nAn action."
        assert error.exit_code == ExitCode.USAGE

    def test_the_package_re_exports_every_class_in_a_sorted_all(self) -> None:
        names: List[str] = [
            "SEInvalidJournalEventException",
            "SEJournalEventInvalidBy",
            "SEJournalEventInvalidKind",
            "SEJournalEventInvalidPid",
            "SEJournalEventInvalidReason",
            "SEJournalEventInvalidTask",
            "SEJournalEventInvalidTime",
            "SEJournalEventInvalidWaited",
        ]

        assert list(journal_event_exceptions.__all__) == sorted(names)
