from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Set

from hscaffold.engine.orchestrator.run.progress.watch.factory.factory import ProgressWatchFactory
from hscaffold.engine.orchestrator.run.progress.watch.watch import ProgressWatch
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from tests.engine.orchestrator.run.progress.watch.helpers import a_console, a_sleep, flat, reporters_of
from tests.engine.orchestrator.run.progress.watch.pull_stand_in import PullRequestSourceStandIn
from tests.engine.orchestrator.run.progress.watch.scripted_source import ScriptedSource


class TestProgressWatchFactory:
    def test_create_gives_a_watch_that_is_not_yet_initialised(self, tmp_path: Path) -> None:
        console, out = a_console()
        source = ScriptedSource(tmp_path, "T9.01", [RunWatchState.ENDED])
        reporters = reporters_of([source], console)
        factory = ProgressWatchFactory(reporters, [source], console)
        watch = factory.create()
        assert isinstance(watch, ProgressWatch)
        assert factory.create() is not watch
        assert watch.rounds == 0
        assert watch.statuses == []
        assert reporters[0].last_report_at is None
        assert source.merged_seen == []
        assert out.getvalue() == ""

    def test_the_created_watch_holds_the_given_inputs(self, tmp_path: Path) -> None:
        console, out = a_console()
        source = ScriptedSource(tmp_path, "T9.01", [RunWatchState.LIVE, RunWatchState.ENDED])
        reporters = reporters_of([source], console)
        pulls = PullRequestSourceStandIn([PullRequestLine(ticket_id="T9.01", number=7, base="develop", conflicts=True)])
        delays: List[float] = []

        async def merged() -> Set[str]:
            return {"T9.01"}

        watch = ProgressWatchFactory(
            reporters,
            [source],
            console,
            pulls=pulls,
            merged=merged,
            config=OrchestratorConfig.model_validate({"report-interval-s": 45}),
            sleep=a_sleep(delays),
        ).create()
        asyncio.run(watch.execute())
        assert reporters[0].reports_built == 2
        assert source.merged_seen == [True, True]
        assert pulls.reads == 2
        assert delays == [45]
        assert "PR #7 of T9.01: conflicts with develop" in flat(out)
