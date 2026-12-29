from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.qa.runner.enums import IncidentReason
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.runner import exception
from hscaffold.module.qa.runner.exception import (
    SEQaRunnerAllowlistUnreadable,
    SEQaRunnerEgressFailed,
    SEQaRunnerEnvironmentFailed,
    SEQaRunnerError,
    SEQaRunnerIsolationAborted,
    SEQaRunnerLedgerUnreadable,
    SEQaRunnerRuntimeMissing,
    SEQaRunnerSettingsUnreadable,
)

PLAIN_SUBCLASSES = [
    SEQaRunnerAllowlistUnreadable,
    SEQaRunnerEgressFailed,
    SEQaRunnerEnvironmentFailed,
    SEQaRunnerLedgerUnreadable,
    SEQaRunnerRuntimeMissing,
    SEQaRunnerSettingsUnreadable,
]


class TestRunnerErrors:
    @pytest.mark.parametrize("error_class", [*PLAIN_SUBCLASSES, SEQaRunnerIsolationAborted])
    def test_each_error_belongs_to_the_runner_family(self, error_class: Type[SEQaRunnerError]) -> None:
        assert issubclass(error_class, SEQaRunnerError)

    def test_the_runner_family_is_a_qa_error(self) -> None:
        assert issubclass(SEQaRunnerError, SEQaError)

    @pytest.mark.parametrize("error_class", [SEQaRunnerError, *PLAIN_SUBCLASSES, SEQaRunnerIsolationAborted])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEQaRunnerError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", PLAIN_SUBCLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEQaRunnerError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_isolation_error_keeps_its_reason_and_its_path(self) -> None:
        error = SEQaRunnerIsolationAborted("Code found.", "Remove it.", IncidentReason.CODE_FILE, "src/app.py")

        assert error.cause == "Code found."
        assert error.action == "Remove it."
        assert error.reason == IncidentReason.CODE_FILE
        assert error.path == "src/app.py"

    def test_the_isolation_error_path_defaults_to_none(self) -> None:
        error = SEQaRunnerIsolationAborted("Mismatch.", "Rebuild.", IncidentReason.CHECKSUM_MISMATCH)

        assert error.reason == IncidentReason.CHECKSUM_MISMATCH
        assert error.path is None

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEQaRunnerAllowlistUnreadable",
            "SEQaRunnerEgressFailed",
            "SEQaRunnerEnvironmentFailed",
            "SEQaRunnerError",
            "SEQaRunnerIsolationAborted",
            "SEQaRunnerLedgerUnreadable",
            "SEQaRunnerRuntimeMissing",
            "SEQaRunnerSettingsUnreadable",
        ]
