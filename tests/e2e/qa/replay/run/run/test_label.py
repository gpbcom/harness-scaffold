from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest

from hscaffold.module.qa.replay.exception import SEReplayArgumentInvalid
from hscaffold.module.qa.replay.text.text import ReplayText
from tests.e2e.qa.replay.run.run.helpers import (
    FINGERPRINT,
    SCENARIO_ID,
    SCRIPT,
    a_failing_attempt,
    a_run,
    a_scenario,
    ledger_bytes,
    ledger_report,
    runs_folder,
)
from tests.e2e.qa.replay.run.run.stand_in_runner import StandInRunner

SAMPLE_SCRIPT = f"""
import json
import os
from pathlib import Path

seen = {{
    "fixtures": os.environ["HSCAFFOLD_QA_FIXTURES"],
    "clock": os.environ["HSCAFFOLD_QA_CLOCK"],
    "folder": os.getcwd(),
}}
Path(os.environ["HSCAFFOLD_QA_EVIDENCE"], "seen.json").write_text(json.dumps(seen), encoding="utf-8")
print("playing")
print(json.dumps({{"scenario": "{SCENARIO_ID}", "passed": True, "outcome": "refused", "evidence": ["seen.json"]}}))
"""


class TestLabel:
    def test_a_quarantined_script_runs_and_no_verdict_is_recorded(self, project: Path) -> None:
        runner = StandInRunner([a_failing_attempt()])
        run = a_run(project, runner, environment=True, flaky_history=[True, False, False, True, False])
        before = ledger_bytes(project)

        asyncio.run(run.execute())

        assert runner.played == [SCENARIO_ID]
        assert run.quarantined is True
        assert run.recorded is False
        assert ReplayText.QUARANTINED.format(scenario=SCENARIO_ID) in run.lines
        assert ledger_bytes(project) == before

    def test_without_an_environment_nothing_is_restored_and_the_replay_is_degraded(self, project: Path) -> None:
        runner = StandInRunner([a_failing_attempt()])
        run = a_run(project, runner, environment=False)

        asyncio.run(run.execute())

        assert runner.restores == 0
        assert run.replay is not None
        assert run.replay.degraded is True
        assert ReplayText.DEGRADED in run.lines
        assert [replay.degraded for replay in ledger_report(project).replays] == [True]

    def test_without_a_runner_the_script_is_played_with_the_fixtures_and_clock_of_the_scenario(
        self, project: Path
    ) -> None:
        (project / SCRIPT).write_text(SAMPLE_SCRIPT, encoding="utf-8")
        run = a_run(project, environment=True, local=True)

        asyncio.run(run.execute())

        folder = runs_folder(project) / f"replay-{FINGERPRINT}-1"
        seen = json.loads((folder / "seen.json").read_text(encoding="utf-8"))
        scenario = a_scenario()
        assert scenario.clock is not None
        assert seen["fixtures"] == ",".join(scenario.fixtures)
        assert seen["clock"] == scenario.clock.isoformat()
        assert Path(seen["folder"]).resolve() == folder.resolve()
        assert run.folder == folder
        assert run.replay is not None
        assert run.replay.outcome.value == "not-reproduced"
        assert run.replay.degraded is True
        assert run.replay.evidence == [f"qa/runs/replay-{FINGERPRINT}-1/seen.json"]

    def test_without_a_runner_or_local_the_script_is_not_played(self, project: Path) -> None:
        (project / SCRIPT).write_text(SAMPLE_SCRIPT, encoding="utf-8")
        run = a_run(project)
        before = ledger_bytes(project)

        with pytest.raises(SEReplayArgumentInvalid):
            asyncio.run(run.execute())

        assert run.runner is None
        assert not runs_folder(project).exists()
        assert ledger_bytes(project) == before

    def test_the_replay_run_imports_no_ai_tool_adapter(self) -> None:
        code = (
            "import sys\n"
            "import hscaffold.module.qa.replay.run.run\n"
            "print([name for name in sys.modules if name.startswith('hscaffold.extension.adapter.ai')])\n"
        )

        done = subprocess.run([sys.executable, "-c", code], capture_output=True, encoding="utf-8", check=False)

        assert done.returncode == 0, done.stderr
        assert done.stdout.strip() == "[]"
