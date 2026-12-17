from __future__ import annotations

from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.run.progress import exception as progress_exceptions
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressError, SEProgressSourceError


class TestProgressErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEProgressError, SEError)

    def test_the_source_error_belongs_to_the_family(self) -> None:
        assert issubclass(SEProgressSourceError, SEProgressError)

    def test_the_message_holds_the_cause_and_the_action(self) -> None:
        message = str(SEProgressSourceError("the journal is gone.", "restart the run."))
        assert "the journal is gone." in message
        assert "restart the run." in message

    def test_the_cause_and_the_action_are_on_two_lines(self) -> None:
        assert str(SEProgressSourceError("cause.", "action.")).splitlines() == ["cause.", "action."]

    def test_all_is_sorted_and_names_both_errors(self) -> None:
        assert progress_exceptions.__all__ == sorted(progress_exceptions.__all__)
        assert {"SEProgressError", "SEProgressSourceError"} <= set(progress_exceptions.__all__)
