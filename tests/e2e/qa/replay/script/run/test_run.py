from __future__ import annotations

import asyncio
import json
import logging
import sys
import time
from pathlib import Path

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.qa.replay.exception import SEReplayScriptUnreadable
from hscaffold.module.qa.replay.script.run.run import ScriptPlayRun
from tests.e2e.qa.replay.script.run.helpers import (
    a_printing_script,
    a_sample_script,
    a_scenario,
    a_silent_script,
    a_sleeping_script,
    fix_the_bug,
    folder_seen,
    heartbeat_of,
    names_seen,
    variables_seen,
)


class TestScriptPlayRun:
    def test_a_run_is_an_asynchronous_runnable_with_nothing_read_yet(self, tmp_path: Path) -> None:
        run = ScriptPlayRun(tmp_path / "script.py", a_scenario(), tmp_path / "evidence")

        assert isinstance(run, AsyncRunnable)
        assert run.attempt is None
        assert run.exit_code is None
        assert ScriptPlayRun.TIMEOUT_S == 600.0

    def test_initialising_creates_the_evidence_folder_and_its_parents(self, tmp_path: Path) -> None:
        folder = tmp_path / "runs" / "replay" / "evidence"
        run = ScriptPlayRun(tmp_path / "script.py", a_scenario(), folder)

        asyncio.run(run.initialize())
        asyncio.run(run.close())

        assert folder.is_dir()

    def test_a_run_that_was_never_initialised_can_be_closed(self, tmp_path: Path) -> None:
        run = ScriptPlayRun(tmp_path / "script.py", a_scenario(), tmp_path / "evidence")

        asyncio.run(run.close())
        asyncio.run(run.close())

        assert run.attempt is None

    def test_a_failed_then_line_is_read_from_the_last_line(self, tmp_path: Path) -> None:
        scenario = a_scenario()
        script = a_sample_script(tmp_path, scenario.id)
        run = ScriptPlayRun(script, scenario, tmp_path / "evidence", interpreter=sys.executable)

        asyncio.run(run.execute())

        assert run.attempt is not None
        assert run.attempt.scenario == scenario.id
        assert run.attempt.passed is False
        assert run.attempt.failed_then == 0
        assert run.attempt.outcome == "line accepted"
        assert run.attempt.evidence == ["environment.json"]
        assert run.exit_code == 1

    def test_a_fixed_bug_gives_a_passing_attempt(self, tmp_path: Path) -> None:
        scenario = a_scenario()
        script = a_sample_script(tmp_path, scenario.id)
        fix_the_bug(script)
        run = ScriptPlayRun(script, scenario, tmp_path / "evidence")

        asyncio.run(run.execute())

        assert run.attempt is not None
        assert run.attempt.passed is True
        assert run.attempt.failed_then is None
        assert run.exit_code == 0

    def test_the_child_sees_the_target_the_clock_the_fixtures_and_the_evidence_folder(self, tmp_path: Path) -> None:
        scenario = a_scenario()
        folder = tmp_path / "evidence"
        script = a_sample_script(tmp_path, scenario.id)
        run = ScriptPlayRun(script, scenario, folder, target="http://127.0.0.1:8080")

        asyncio.run(run.execute())

        variables = variables_seen(folder)
        assert variables[ScriptPlayRun.TARGET_VARIABLE] == "http://127.0.0.1:8080"
        assert variables[ScriptPlayRun.CLOCK_VARIABLE] == "2027-03-02T09:30:00+01:00"
        assert variables[ScriptPlayRun.FIXTURES_VARIABLE] == "company-small,work-order-closed"
        assert variables[ScriptPlayRun.EVIDENCE_VARIABLE] == str(folder)
        assert Path(folder_seen(folder)).resolve() == folder.resolve()

    def test_a_target_and_a_clock_that_are_not_given_are_not_set(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("HSCAFFOLD_QA_TARGET", raising=False)
        monkeypatch.delenv("HSCAFFOLD_QA_CLOCK", raising=False)
        scenario = a_scenario().model_copy(update={"clock": None})
        folder = tmp_path / "evidence"
        script = a_sample_script(tmp_path, scenario.id)

        asyncio.run(ScriptPlayRun(script, scenario, folder).execute())

        variables = variables_seen(folder)
        assert "HSCAFFOLD_QA_TARGET" not in variables
        assert "HSCAFFOLD_QA_CLOCK" not in variables

    def test_a_hidden_variable_is_absent_from_the_child(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SAMPLE_REPLAY_TOKEN", "not-a-real-token")
        monkeypatch.setenv("SAMPLE_REPLAY_KEPT", "kept")
        scenario = a_scenario()
        folder = tmp_path / "evidence"
        script = a_sample_script(tmp_path, scenario.id)

        asyncio.run(ScriptPlayRun(script, scenario, folder, hidden=["SAMPLE_REPLAY_TOKEN"]).execute())

        names = names_seen(folder)
        assert "SAMPLE_REPLAY_TOKEN" not in names
        assert "SAMPLE_REPLAY_KEPT" in names

    def test_a_script_that_prints_nothing_is_unreadable(self, tmp_path: Path) -> None:
        run = ScriptPlayRun(a_silent_script(tmp_path), a_scenario(), tmp_path / "evidence")

        with pytest.raises(SEReplayScriptUnreadable):
            asyncio.run(run.execute())

        assert run.attempt is None

    @pytest.mark.parametrize(
        "line",
        [
            "not json",
            json.dumps(["SC-1.4-TECH-0042"]),
            json.dumps({"scenario": "SC-1.4-TECH-0042", "passed": False, "outcome": "line accepted"}),
            json.dumps({"scenario": "SC-OTHER", "passed": True, "outcome": "line refused", "evidence": []}),
        ],
        ids=["invalid-json", "no-object", "refused-attempt", "scenario-mismatch"],
    )
    def test_a_last_line_that_is_no_attempt_of_the_scenario_is_unreadable(self, tmp_path: Path, line: str) -> None:
        script = a_printing_script(tmp_path, [line])
        run = ScriptPlayRun(script, a_scenario(), tmp_path / "evidence")

        with pytest.raises(SEReplayScriptUnreadable):
            asyncio.run(run.execute())

        assert run.attempt is None

    def test_a_refusal_is_logged_without_what_the_script_printed(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        script = a_printing_script(tmp_path, ["private-marker-7f3a"])
        run = ScriptPlayRun(script, a_scenario(), tmp_path / "evidence")

        with pytest.raises(SEReplayScriptUnreadable):
            asyncio.run(run.execute())

        assert any(record.levelno == logging.ERROR for record in caplog.records)
        assert "private-marker-7f3a" not in caplog.text

    def test_a_script_past_the_timeout_is_unreadable_and_leaves_no_process_running(self, tmp_path: Path) -> None:
        script = a_sleeping_script(tmp_path)
        run = ScriptPlayRun(script, a_scenario(), tmp_path / "evidence", timeout_s=3.0)

        with pytest.raises(SEReplayScriptUnreadable):
            asyncio.run(run.execute())

        beats = heartbeat_of(script).stat().st_size
        time.sleep(0.5)
        assert heartbeat_of(script).stat().st_size == beats
