from __future__ import annotations

from pathlib import Path

from hscaffold.model.module.qa.judge.enums import MissionOutcome
from tests.module.qa.verdict.run.run.helpers import (
    CLERK,
    SCENARIO_A,
    SCENARIO_B,
    TECHNICIAN,
    agent_finding,
    answer_for,
    build_run,
    failing,
    judge,
    passing,
)
from tests.module.qa.verdict.run.stand_in_agent import CannedTriageAgent
from tests.module.qa.verdict.stand_in_runner import ScriptedRunner


class TestDeterminism:
    def test_two_runs_on_the_same_inputs_write_byte_identical_verdicts_and_equal_verdicts(self, tmp_path: Path) -> None:
        runs = []
        for name in ("first", "second"):
            folder = tmp_path / name
            plays = {SCENARIO_A: [failing(SCENARIO_A), failing(SCENARIO_A)], SCENARIO_B: [passing(SCENARIO_B)] * 2}
            answers = {SCENARIO_A: answer_for(SCENARIO_A), "F-1": answer_for("F-1", severity="S2")}
            runner = ScriptedRunner(plays)
            agent = CannedTriageAgent(folder, answers)
            missions = {TECHNICIAN: MissionOutcome.PARTLY, CLERK: MissionOutcome.SUCCEEDED}
            attempts = [failing(SCENARIO_A), failing(SCENARIO_B, "timeout")]
            runs.append(
                judge(build_run(folder, runner, agent, attempts, findings=[agent_finding("F-1")], missions=missions))
            )

        first, second = runs
        assert first.path is not None
        assert second.path is not None
        assert first.path.read_bytes() == second.path.read_bytes()
        assert first.verdict is not None
        assert first.verdict == second.verdict
