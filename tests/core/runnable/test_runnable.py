from __future__ import annotations

import logging
from logging import getLogger
from typing import List

import pytest

from hscaffold.core.runnable.synchronous import Runnable
from tests.core.runnable.recording_runnable import RecordingRunnable


class TestRunnable:
    def test_execute_initialises_runs_and_closes_in_order(self) -> None:
        runnable = RecordingRunnable()
        runnable.execute()
        assert runnable.steps == ["initialize", "run", "close"]

    @pytest.mark.parametrize(
        ("fail_at", "steps"),
        [("initialize", ["initialize", "close"]), ("run", ["initialize", "run", "close"])],
    )
    def test_a_failed_step_is_raised_unchanged_and_close_still_runs(self, fail_at: str, steps: List[str]) -> None:
        runnable = RecordingRunnable(fail_at)
        with pytest.raises(ValueError, match=f"The {fail_at} step failed."):
            runnable.execute()
        assert runnable.steps == steps

    def test_a_failure_is_logged_with_its_type_and_never_its_text(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(ValueError, match="step failed"):
            RecordingRunnable("run").execute()
        errors = [record.getMessage() for record in caplog.records if record.levelno == logging.ERROR]
        assert errors == ["Failed to execute RecordingRunnable: ValueError."]

    def test_a_run_is_logged_at_info(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.INFO):
            RecordingRunnable().execute()
        assert "Ran RecordingRunnable." in caplog.messages

    def test_without_a_logger_the_runnable_makes_its_own(self) -> None:
        assert RecordingRunnable().logger is getLogger("hscaffold.core.runnable.synchronous")

    def test_the_lifecycle_methods_are_abstract(self) -> None:
        assert Runnable.__abstractmethods__ == frozenset({"initialize", "run", "close"})
