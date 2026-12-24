from __future__ import annotations

import asyncio
import datetime
import io
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.replay.replay import QaReplay
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from hscaffold.module.qa.verdict.exception import SEVerdictRestoreFailed
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner

SCRIPT = "qa/scripts/1.4/sample.py"
BUILD = "build-2"
TODAY = datetime.date(2027, 3, 4)
FIXED_FLAG = "fixed.flag"
SCRIPT_TEXT = """\
import json
from pathlib import Path

passed = (Path(__file__).resolve().parents[3] / "fixed.flag").is_file()
Path("response.txt").write_text("response\\n", encoding="utf-8")
attempt = {"scenario": "SC-1.4-TECH-0042", "passed": passed, "outcome": "line", "evidence": ["response.txt"]}
if not passed:
    attempt["failed-then"] = 0
print("running the sample script")
print(json.dumps(attempt))
"""


class UnrestorableRunner(ScriptRunner):
    """A script runner whose test environment cannot be restored."""

    async def restore(self) -> None:
        raise SEVerdictRestoreFailed("The environment cannot be restored.", "Restore it, then run again.")

    async def play(self, scenario: str) -> ScriptAttempt:
        raise AssertionError(f"The script of {scenario} must not be played.")


def a_report() -> BugReport:
    data = FleetContract(ContractName.BUG_REPORT).example().model_dump(mode="json", exclude_unset=True)
    data["script"] = SCRIPT
    return BugReport.model_validate(data)


def a_project(project: Path) -> Path:
    BugLedger(project / "qa" / "ledger").write(a_report())
    scenario = QaScenario.model_validate(FleetContract(ContractName.SCENARIO).example())
    ScenarioStore(project / "qa" / "scenarios").write(scenario)
    script = project / SCRIPT
    script.parent.mkdir(parents=True)
    script.write_text(SCRIPT_TEXT, encoding="utf-8")
    return project


def a_console() -> Tuple[TerminalConsole, io.StringIO]:
    stream = io.StringIO()
    probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True)
    return TerminalConsole(probe=probe), stream


def a_replay(
    project: Path,
    fingerprint: Optional[str] = None,
    item: Optional[str] = None,
    adapter: Optional[ProjectToolAdapter] = None,
    runner: Optional[ScriptRunner] = None,
    environment: bool = False,
    local: bool = True,
) -> Tuple[ExitCode, List[str]]:
    console, stream = a_console()
    replay = QaReplay(
        project,
        fingerprint=fingerprint,
        item=item,
        build=BUILD,
        adapter=adapter,
        runner=runner,
        environment=environment,
        console=console,
        today=TODAY,
        local=local,
    )
    code = asyncio.run(replay.replay())
    return code, stream.getvalue().splitlines()


def without_run_number(lines: List[str]) -> List[str]:
    """Hide the number of the replay in the evidence folder, which grows with each recorded replay."""
    return [re.sub(r"(replay-bug-[0-9a-f]{16})-\d+", r"\1-N", line) for line in lines]


def ledger_bytes(project: Path) -> Dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted((project / "qa" / "ledger").iterdir())}


def recorded_replays(project: Path) -> List[Dict[str, JsonValue]]:
    path = project / "qa" / "ledger" / f"{a_report().fingerprint}.json"
    replays: List[Dict[str, JsonValue]] = json.loads(path.read_text(encoding="utf-8")).get("replays", [])
    return replays
