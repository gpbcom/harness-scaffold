from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.hook.exception import (
    SEHookError,
    SEHookEventUnreadableError,
    SEHookSetUnreadableError,
    SEHookTimeoutError,
    SEHookUnknownError,
)


class TestHookErrors:
    @pytest.mark.parametrize(
        "error_class",
        [SEHookEventUnreadableError, SEHookSetUnreadableError, SEHookTimeoutError, SEHookUnknownError],
    )
    def test_every_hook_error_is_a_hook_error(self, error_class: type) -> None:
        assert issubclass(error_class, SEHookError)
        assert issubclass(error_class, SEError)

    @pytest.mark.parametrize("error_class", [SEHookTimeoutError, SEHookUnknownError])
    def test_an_unknown_or_late_hook_exits_with_the_usage_code(self, error_class: Type[SEHookError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize(
        "error_class",
        [SEHookError, SEHookEventUnreadableError, SEHookSetUnreadableError],
    )
    def test_the_other_hook_errors_exit_with_the_failure_code(self, error_class: Type[SEHookError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEHookUnknownError, SEHookTimeoutError])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEHookError]) -> None:
        error = error_class("The hook 'x' went wrong.", "Fix the hook.")

        assert error.cause == "The hook 'x' went wrong."
        assert error.action == "Fix the hook."
