from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.exception import SERuleError
from hscaffold.module.rule.lesson.exception import (
    SERuleLessonError,
    SERuleLessonInputMissingError,
    SERuleLessonPageUnreadableError,
    SERuleLessonUnknownError,
)


class TestRuleLessonErrors:
    @pytest.mark.parametrize(
        ("error_class", "exit_code"),
        [
            (SERuleLessonError, ExitCode.FAILURE),
            (SERuleLessonInputMissingError, ExitCode.USAGE),
            (SERuleLessonPageUnreadableError, ExitCode.FAILURE),
            (SERuleLessonUnknownError, ExitCode.USAGE),
        ],
    )
    def test_each_error_has_its_exit_code(self, error_class: Type[SERuleLessonError], exit_code: ExitCode) -> None:
        assert exit_code == error_class.EXIT_CODE

    @pytest.mark.parametrize(
        "error_class",
        [
            SERuleLessonError,
            SERuleLessonInputMissingError,
            SERuleLessonPageUnreadableError,
            SERuleLessonUnknownError,
        ],
    )
    def test_every_error_is_a_lesson_error_and_a_rule_error(self, error_class: Type[SERuleLessonError]) -> None:
        assert issubclass(error_class, SERuleLessonError)
        assert issubclass(error_class, SERuleError)

    def test_an_error_keeps_its_cause_and_its_action(self) -> None:
        error = SERuleLessonUnknownError("No lesson L-09.", "List the lessons.")

        assert error.cause == "No lesson L-09."
        assert error.action == "List the lessons."
