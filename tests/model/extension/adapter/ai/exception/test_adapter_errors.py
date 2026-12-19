from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.ai import exception as adapter_exceptions
from hscaffold.model.extension.adapter.ai.exception import (
    SEAdapterError,
    SEAdapterHeadlessUnavailable,
    SEAdapterHookEventUnreadable,
    SEAdapterKindUnsupported,
    SEAdapterOutputUnreadable,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)

SUBCLASSES = [
    SEAdapterHeadlessUnavailable,
    SEAdapterHookEventUnreadable,
    SEAdapterKindUnsupported,
    SEAdapterOutputUnreadable,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
]


class TestAdapterErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEAdapterError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_error_derives_from_the_family_base(self, error_class: Type[SEAdapterError]) -> None:
        assert issubclass(error_class, SEAdapterError)

    @pytest.mark.parametrize("error_class", [SEAdapterError, *SUBCLASSES])
    def test_the_adapter_id_is_stored_stripped(self, error_class: Type[SEAdapterError]) -> None:
        error = error_class("  claude-code ", "Cause.", "Action.")
        assert error.adapter_id == "claude-code"

    @pytest.mark.parametrize("error_class", [SEAdapterError, *SUBCLASSES])
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEAdapterError]) -> None:
        error = error_class("claude-code", " The cause. ", " The action. ")
        assert error.message == "The cause.\nThe action."
        assert str(error) == "The cause.\nThe action."

    @pytest.mark.parametrize(
        ("error_class", "exit_code"),
        [
            (SEAdapterError, ExitCode.FAILURE),
            (SEAdapterHeadlessUnavailable, ExitCode.FAILURE),
            (SEAdapterHookEventUnreadable, ExitCode.USAGE),
            (SEAdapterKindUnsupported, ExitCode.FAILURE),
            (SEAdapterOutputUnreadable, ExitCode.FAILURE),
            (SEAdapterScopeUnsupported, ExitCode.USAGE),
            (SEAdapterTierUnknown, ExitCode.USAGE),
        ],
    )
    def test_the_exit_code_of_each_error(self, error_class: Type[SEAdapterError], exit_code: ExitCode) -> None:
        assert error_class("claude-code", "Cause.", "Action.").exit_code is exit_code

    def test_the_package_exports_the_seven_classes_in_a_sorted_all(self) -> None:
        assert list(adapter_exceptions.__all__) == sorted(adapter_exceptions.__all__)
        assert set(adapter_exceptions.__all__) == {
            "SEAdapterError",
            "SEAdapterHeadlessUnavailable",
            "SEAdapterHookEventUnreadable",
            "SEAdapterKindUnsupported",
            "SEAdapterOutputUnreadable",
            "SEAdapterScopeUnsupported",
            "SEAdapterTierUnknown",
        }
