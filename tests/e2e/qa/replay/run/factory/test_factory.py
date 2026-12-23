from __future__ import annotations

import asyncio
from pathlib import Path

from hscaffold.module.qa.replay.run.factory.factory import QaReplayRunFactory
from hscaffold.module.qa.replay.run.run import QaReplayRun
from tests.e2e.qa.replay.run.run.helpers import (
    BUILD,
    FINGERPRINT,
    TODAY,
    a_failing_attempt,
    build_project,
    ledger_folder,
    runs_folder,
    scenarios_folder,
)
from tests.e2e.qa.replay.run.run.stand_in_runner import StandInRunner


class TestQaReplayRunFactory:
    def test_create_gives_a_new_uninitialised_run_each_call(self, tmp_path: Path) -> None:
        factory = QaReplayRunFactory(
            tmp_path,
            ledger_folder(tmp_path),
            scenarios_folder(tmp_path),
            runs_folder(tmp_path),
            FINGERPRINT,
            BUILD,
        )

        first = factory.create()
        second = factory.create()

        assert isinstance(first, QaReplayRun)
        assert first is not second
        assert first.report is None
        assert first.replay is None
        assert first.lines == []
        assert first.recorded is False
        assert not ledger_folder(tmp_path).exists()

    def test_the_created_run_holds_the_inputs_of_the_factory(self, tmp_path: Path) -> None:
        project = build_project(tmp_path)
        runner = StandInRunner([a_failing_attempt()])
        run = QaReplayRunFactory(
            project,
            ledger_folder(project),
            scenarios_folder(project),
            runs_folder(project),
            FINGERPRINT,
            BUILD,
            runner=runner,
            environment=True,
            today=TODAY,
        ).create()

        asyncio.run(run.execute())

        assert runner.restores == 1
        assert run.replay is not None
        assert run.replay.build == BUILD
        assert run.replay.date == TODAY
