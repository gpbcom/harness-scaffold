from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path

import pytest

from hscaffold.module.qa.replay.exception import SEReplayScriptUnreadable
from hscaffold.module.qa.replay.script.runner.runner import ProcessScriptRunner
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner
from tests.e2e.qa.replay.script.run.helpers import (
    a_sample_script,
    a_scenario,
    a_silent_script,
    names_seen,
    variables_seen,
)


class TestProcessScriptRunner:
    def test_it_is_a_script_runner_that_has_played_nothing(self, tmp_path: Path) -> None:
        runner = ProcessScriptRunner(tmp_path / "script.py", a_scenario(), tmp_path / "evidence")

        assert isinstance(runner, ScriptRunner)
        assert runner.plays == 0

    def test_restoring_does_nothing_and_warns(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        folder = tmp_path / "evidence"
        runner = ProcessScriptRunner(tmp_path / "script.py", a_scenario(), folder)

        asyncio.run(runner.restore())

        assert any(record.levelno == logging.WARNING for record in caplog.records)
        assert runner.plays == 0
        assert not folder.exists()

    def test_two_plays_of_the_same_build_give_the_same_attempt(self, tmp_path: Path) -> None:
        scenario = a_scenario()
        runner = ProcessScriptRunner(a_sample_script(tmp_path, scenario.id), scenario, tmp_path / "evidence")

        first = asyncio.run(runner.play(scenario.id))
        second = asyncio.run(runner.play(scenario.id))

        assert first == second
        assert first.scenario == scenario.id
        assert first.passed is False
        assert first.failed_then == 0
        assert first.evidence == ["environment.json"]
        assert runner.plays == 2

    def test_a_play_hands_its_target_and_hidden_names_to_the_run(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SAMPLE_REPLAY_TOKEN", "not-a-real-token")
        scenario = a_scenario()
        folder = tmp_path / "evidence"
        runner = ProcessScriptRunner(
            a_sample_script(tmp_path, scenario.id),
            scenario,
            folder,
            target="http://127.0.0.1:8080",
            hidden=["SAMPLE_REPLAY_TOKEN"],
            interpreter=sys.executable,
        )

        asyncio.run(runner.play(scenario.id))

        assert variables_seen(folder)["HSCAFFOLD_QA_TARGET"] == "http://127.0.0.1:8080"
        assert "SAMPLE_REPLAY_TOKEN" not in names_seen(folder)

    def test_an_unreadable_script_is_passed_on(self, tmp_path: Path) -> None:
        scenario = a_scenario()
        runner = ProcessScriptRunner(a_silent_script(tmp_path), scenario, tmp_path / "evidence")

        with pytest.raises(SEReplayScriptUnreadable):
            asyncio.run(runner.play(scenario.id))

        assert runner.plays == 0
