from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.document.exception import (
    SEDocumentError,
    SEDocumentIconListInvalid,
    SEDocumentIconListUnreadable,
    SEDocumentIconUnknown,
    SEDocumentIconWordUnknown,
)

SUBCLASSES = [
    SEDocumentIconListInvalid,
    SEDocumentIconListUnreadable,
    SEDocumentIconUnknown,
    SEDocumentIconWordUnknown,
]


class TestDocumentErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SEDocumentError, SEError)
        assert SEDocumentError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_document_error_is_a_document_error(self, error_class: Type[SEDocumentError]) -> None:
        assert issubclass(error_class, SEDocumentError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_document_error_fails(self, error_class: Type[SEDocumentError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEDocumentError, *SUBCLASSES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEDocumentError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
