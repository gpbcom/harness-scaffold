from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.qa.replay.exception import SEReplayScriptUnreadable
from hscaffold.module.qa.replay.script.run.factory.factory import ScriptPlayRunFactory
from hscaffold.module.qa.replay.script.run.run import ScriptPlayRun
from tests.e2e.qa.replay.script.run.helpers import (
    a_sample_script,
    a_scenario,
    a_sleeping_script,
    names_seen,
    variables_seen,
)


class TestScriptPlayRunFactory:
    def test_each_call_gives_a_new_run_that_is_not_initialised(self, tmp_path: Path) -> None:
        folder = tmp_path / "evidence"
        factory = ScriptPlayRunFactory(tmp_path / "script.py", a_scenario(), folder)

        first = factory.create()
        second = factory.create()

        assert isinstance(factory, RunnableFactory)
        assert isinstance(first, ScriptPlayRun)
        assert first is not second
        assert first.attempt is None
        assert second.exit_code is None
        assert not folder.exists()

    def test_every_run_is_built_with_the_arguments_of_the_factory(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SAMPLE_REPLAY_TOKEN", "not-a-real-token")
        scenario = a_scenario()
        folder = tmp_path / "evidence"
        factory = ScriptPlayRunFactory(
            a_sample_script(tmp_path, scenario.id),
            scenario,
            folder,
            target="http://127.0.0.1:8080",
            hidden=["SAMPLE_REPLAY_TOKEN"],
            interpreter=sys.executable,
        )

        for run in (factory.create(), factory.create()):
            asyncio.run(run.execute())

            assert variables_seen(folder)[ScriptPlayRun.TARGET_VARIABLE] == "http://127.0.0.1:8080"
            assert "SAMPLE_REPLAY_TOKEN" not in names_seen(folder)
            assert run.attempt is not None
            assert run.attempt.scenario == scenario.id

    def test_the_timeout_of_the_factory_bounds_its_runs(self, tmp_path: Path) -> None:
        factory = ScriptPlayRunFactory(a_sleeping_script(tmp_path), a_scenario(), tmp_path / "evidence", timeout_s=1.0)

        with pytest.raises(SEReplayScriptUnreadable):
            asyncio.run(factory.create().execute())
