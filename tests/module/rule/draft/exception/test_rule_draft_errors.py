from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.draft.exception import (
    SERuleDraftAgentConfirmationError,
    SERuleDraftError,
    SERuleDraftStageError,
    SERuleDraftUnreadableError,
)
from hscaffold.module.rule.exception import SERuleError


class TestRuleDraftErrors:
    @pytest.mark.parametrize(
        "error_class",
        [SERuleDraftAgentConfirmationError, SERuleDraftStageError, SERuleDraftUnreadableError],
    )
    def test_every_draft_error_is_a_draft_error(self, error_class: type) -> None:
        assert issubclass(error_class, SERuleDraftError)

    def test_the_draft_error_is_a_rule_error(self) -> None:
        assert issubclass(SERuleDraftError, SERuleError)
        assert issubclass(SERuleDraftError, SEError)

    def test_an_unreadable_draft_exits_with_the_usage_code(self) -> None:
        assert SERuleDraftUnreadableError.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize(
        "error_class",
        [SERuleDraftError, SERuleDraftAgentConfirmationError, SERuleDraftStageError],
    )
    def test_the_other_draft_errors_exit_with_the_failure_code(self, error_class: Type[SERuleDraftError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    def test_an_error_keeps_its_cause_and_its_action(self) -> None:
        error = SERuleDraftUnreadableError("The draft 'x' is unreadable.", "Write it again.")

        assert error.cause == "The draft 'x' is unreadable."
        assert error.action == "Write it again."
