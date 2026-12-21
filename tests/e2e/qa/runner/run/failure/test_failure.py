from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.module.qa.runner.exception import SEQaRunnerEgressFailed
from tests.e2e.qa.runner.run.helpers import a_run, execute, stored_record


class TestRunFailure:
    def test_a_container_that_exits_with_one_is_not_completed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_EXIT", "1")
        run = execute(a_run(tmp_path))
        assert run.record is not None
        assert run.record.status is RunStatus.ABORTED_ENV
        assert run.record.failure is not None
        assert "exit code 1" in run.record.failure

    def test_a_failed_run_is_started_again_by_the_next_delivery(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_EXIT", "1")
        first = execute(a_run(tmp_path))
        monkeypatch.delenv("HSCAFFOLD_STAND_IN_EXIT")
        second = execute(a_run(tmp_path, first.run_input))
        assert second.duplicate is False
        assert second.record is not None
        assert (second.record.attempt, second.record.status) == (2, RunStatus.COMPLETED)
        stored = stored_record(tmp_path, first.run_input)
        assert stored is not None
        assert stored.status is RunStatus.COMPLETED

    def test_a_run_whose_runtime_cannot_be_spawned_is_aborted_not_left_running(self, tmp_path: Path) -> None:
        run = a_run(tmp_path, runtime=[str(tmp_path / "no-such-runtime")])
        with pytest.raises(SEQaRunnerEgressFailed):
            execute(run)
        assert run.record is not None
        assert run.record.status is RunStatus.ABORTED_ENV
