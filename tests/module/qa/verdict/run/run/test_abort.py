from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.model.module.qa.enums import ReleaseStatus
from hscaffold.model.module.qa.judge.enums import MissionOutcome
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.module.qa.verdict.exception import SEVerdictInputMissing
from tests.module.qa.verdict.run.run.helpers import (
    CLERK,
    SCENARIO_A,
    SCENARIO_B,
    TECHNICIAN,
    build_record,
    build_run,
    failing,
    judge,
    passing,
)
from tests.module.qa.verdict.run.stand_in_agent import CannedTriageAgent
from tests.module.qa.verdict.stand_in_runner import ScriptedRunner


class TestAbort:
    def test_a_runner_that_cannot_restore_aborts_the_release_and_leaves_the_inputs_unchanged(
        self, folder: Path
    ) -> None:
        runner = ScriptedRunner({}, restorable=False)
        agent = CannedTriageAgent(folder, {})
        attempts = [failing(SCENARIO_A), passing(SCENARIO_B)]
        before = [attempt.model_dump() for attempt in attempts]

        run = judge(build_run(folder, runner, agent, attempts))

        assert run.verdict is not None
        assert run.verdict.release_status is ReleaseStatus.ABORTED
        assert run.verdict.persona_verdicts == []
        assert run.verdict.provisional == []
        assert run.verdict.counts == FindingCounts()
        assert run.outcomes == []
        assert agent.asked == []
        assert {result.id: result.status for result in run.results}[SCENARIO_A] is ScriptStatus.FAIL
        assert {result.id: result.attempts for result in run.results}[SCENARIO_A] == 1
        assert [attempt.model_dump() for attempt in attempts] == before
        assert (folder / "verdicts.json").is_file()

    @pytest.mark.parametrize("status", ["aborted-env", "aborted-isolation"])
    def test_an_aborted_record_gives_aborted_with_no_re_run(self, folder: Path, status: str) -> None:
        runner = ScriptedRunner({SCENARIO_A: [failing(SCENARIO_A), failing(SCENARIO_A)]})
        agent = CannedTriageAgent(folder, {})
        attempts = [failing(SCENARIO_A), passing(SCENARIO_B)]

        run = judge(build_run(folder, runner, agent, attempts, record=build_record(status)))

        assert run.verdict is not None
        assert run.verdict.release_status is ReleaseStatus.ABORTED
        assert run.verdict.persona_verdicts == []
        assert runner.restores == 0
        assert runner.played == []
        assert agent.asked == []

    def test_a_missing_mission_for_an_applicable_persona_raises_and_writes_no_file(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})
        missions = {CLERK: MissionOutcome.SUCCEEDED}
        run = build_run(folder, runner, agent, missions=missions)

        with pytest.raises(SEVerdictInputMissing):
            asyncio.run(run.execute())

        assert not (folder / "verdicts.json").exists()
        assert TECHNICIAN not in missions

    def test_an_attempt_of_an_unknown_scenario_raises_in_initialize(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})
        run = build_run(folder, runner, agent, [passing("SC-1.1-UC-F1-99-09")])

        with pytest.raises(SEVerdictInputMissing):
            asyncio.run(run.initialize())

        assert not (folder / "verdicts.json").exists()
