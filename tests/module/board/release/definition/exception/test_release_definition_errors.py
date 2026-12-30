from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.release.definition import exception as definition_exception
from hscaffold.module.board.release.definition.exception import (
    SEReleaseDefinitionError,
    SEReleaseDefinitionPageUnreadable,
)

EXPECTED_CODES = [
    (SEReleaseDefinitionError, ExitCode.FAILURE),
    (SEReleaseDefinitionPageUnreadable, ExitCode.USAGE),
]


class TestReleaseDefinitionErrors:
    def test_the_base_error_is_an_error(self) -> None:
        assert issubclass(SEReleaseDefinitionError, SEError)

    def test_an_unreadable_page_is_a_release_definition_error(self) -> None:
        assert issubclass(SEReleaseDefinitionPageUnreadable, SEReleaseDefinitionError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_release_definition_error_has_its_exit_code(
        self, error_class: Type[SEReleaseDefinitionError], code: ExitCode
    ) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [item[0] for item in EXPECTED_CODES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEReleaseDefinitionError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_exports_are_sorted(self) -> None:
        assert definition_exception.__all__ == sorted(definition_exception.__all__)

    def test_every_error_is_exported(self) -> None:
        expected = {item[0].__name__ for item in EXPECTED_CODES}

        assert set(definition_exception.__all__) == expected
