from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.replay import exception
from hscaffold.module.qa.replay.exception import (
    SEReplayArgumentInvalid,
    SEReplayEnvironmentAborted,
    SEReplayError,
    SEReplayFingerprintUnknown,
    SEReplayItemUnreadable,
    SEReplayScenarioMissing,
    SEReplayScriptMissing,
    SEReplayScriptUnreadable,
)

FAILURE_CLASSES = [
    SEReplayEnvironmentAborted,
    SEReplayFingerprintUnknown,
    SEReplayItemUnreadable,
    SEReplayScenarioMissing,
    SEReplayScriptMissing,
    SEReplayScriptUnreadable,
]

LEAF_CLASSES = [SEReplayArgumentInvalid, *FAILURE_CLASSES]


class TestReplayErrors:
    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_each_error_belongs_to_the_replay_family(self, error_class: Type[SEReplayError]) -> None:
        assert issubclass(error_class, SEReplayError)

    @pytest.mark.parametrize("error_class", [SEReplayError, *LEAF_CLASSES])
    def test_each_class_belongs_to_the_qa_family(self, error_class: Type[SEReplayError]) -> None:
        assert issubclass(error_class, SEQaError)

    def test_a_wrong_argument_exits_with_the_usage_code(self) -> None:
        assert SEReplayArgumentInvalid.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", [SEReplayError, *FAILURE_CLASSES])
    def test_every_other_class_exits_with_the_failure_code(self, error_class: Type[SEReplayError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEReplayError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == error_class.EXIT_CODE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEReplayArgumentInvalid",
            "SEReplayEnvironmentAborted",
            "SEReplayError",
            "SEReplayFingerprintUnknown",
            "SEReplayItemUnreadable",
            "SEReplayScenarioMissing",
            "SEReplayScriptMissing",
            "SEReplayScriptUnreadable",
        ]
