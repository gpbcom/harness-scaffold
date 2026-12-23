from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.module.qa.replay.exception import (
    SEReplayEnvironmentAborted,
    SEReplayFingerprintUnknown,
    SEReplayScenarioMissing,
    SEReplayScriptMissing,
)
from hscaffold.module.qa.verdict.exception import SEVerdictRestoreFailed
from tests.e2e.qa.replay.run.run.helpers import (
    SCENARIO_ID,
    SCRIPT,
    a_failing_attempt,
    a_run,
    ledger_bytes,
    project_files,
    scenarios_folder,
)
from tests.e2e.qa.replay.run.run.stand_in_runner import StandInRunner


class TestRefusal:
    def test_an_unknown_fingerprint_is_refused_and_nothing_is_written(self, project: Path) -> None:
        runner = StandInRunner([a_failing_attempt()])
        run = a_run(project, runner, environment=True, fingerprint="bug-0000000000000000")
        before = project_files(project)

        with pytest.raises(SEReplayFingerprintUnknown):
            asyncio.run(run.execute())

        assert project_files(project) == before
        assert runner.played == []

    def test_a_missing_script_is_refused_and_its_path_named(self, project: Path) -> None:
        (project / SCRIPT).unlink()
        runner = StandInRunner([a_failing_attempt()])
        run = a_run(project, runner)
        before = project_files(project)

        with pytest.raises(SEReplayScriptMissing) as error:
            asyncio.run(run.execute())

        assert SCRIPT in error.value.cause
        assert project_files(project) == before
        assert runner.played == []

    def test_a_missing_scenario_is_refused(self, project: Path) -> None:
        (scenarios_folder(project) / "1.4" / f"{SCENARIO_ID}.yaml").unlink()
        runner = StandInRunner([a_failing_attempt()])
        run = a_run(project, runner)

        with pytest.raises(SEReplayScenarioMissing):
            asyncio.run(run.execute())

        assert runner.played == []

    def test_a_failed_restore_aborts_and_leaves_the_ledger_unchanged(self, project: Path) -> None:
        runner = StandInRunner([a_failing_attempt()], restore_fails=True)
        run = a_run(project, runner, environment=True)
        before = ledger_bytes(project)

        with pytest.raises(SEReplayEnvironmentAborted) as error:
            asyncio.run(run.execute())

        assert isinstance(error.value.__cause__, SEVerdictRestoreFailed)
        assert "aborted-env" in error.value.message
        assert ledger_bytes(project) == before
        assert runner.played == []
        assert run.recorded is False
