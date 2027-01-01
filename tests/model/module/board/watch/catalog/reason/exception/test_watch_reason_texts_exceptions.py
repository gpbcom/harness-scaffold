from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.catalog.reason import exception
from hscaffold.model.module.board.watch.catalog.reason.exception import (
    SEInvalidWatchReasonTextsException,
    SEWatchReasonTextsInvalidText,
)


class TestWatchReasonTextsExceptions:
    def test_the_base_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidWatchReasonTextsException, SEInvalidModelException)

    def test_an_invalid_text_is_a_watch_reason_texts_exception(self) -> None:
        assert issubclass(SEWatchReasonTextsInvalidText, SEInvalidWatchReasonTextsException)

    def test_the_package_lists_the_two_exceptions_sorted(self) -> None:
        assert exception.__all__ == ["SEInvalidWatchReasonTextsException", "SEWatchReasonTextsInvalidText"]
