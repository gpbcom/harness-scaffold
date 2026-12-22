from __future__ import annotations

from pathlib import Path

from hscaffold.module.qa.verdict.run.factory.factory import JudgeRunFactory
from hscaffold.module.qa.verdict.run.run import JudgeRun
from tests.module.qa.verdict.run.run.helpers import (
    build_config,
    build_manifest,
    build_personas,
    build_record,
    build_scenarios,
    default_missions,
    passing_attempts,
)
from tests.module.qa.verdict.run.stand_in_agent import CannedTriageAgent
from tests.module.qa.verdict.stand_in_runner import ScriptedRunner


class TestJudgeRunFactory:
    def test_create_returns_a_judge_run_holding_the_inputs(self, tmp_path: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(tmp_path, {})
        record = build_record()
        factory = JudgeRunFactory(
            build_config(),
            record,
            tmp_path,
            passing_attempts(),
            [],
            build_scenarios(),
            build_personas(),
            build_manifest(),
            default_missions(),
            runner,
            agent=agent,
        )

        run = factory.create()

        assert isinstance(run, JudgeRun)
        assert run.record == record
        assert run.folder == tmp_path
        assert run.runner is runner
        assert run.verdict is None
