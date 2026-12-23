from __future__ import annotations

import datetime
from pathlib import Path
from typing import Dict, Optional, Sequence

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.replay.run.run import QaReplayRun
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner

FINGERPRINT = "bug-5c0d2f19a7e3b641"
SCENARIO_ID = "SC-1.4-TECH-0042"
SCRIPT = "qa/scripts/1.4/test_sc_0042.py"
BUILD = "build-1.4.0-rc2"
TODAY = datetime.date(2027, 3, 9)


def ledger_folder(project: Path) -> Path:
    return project / "qa" / "ledger"


def scenarios_folder(project: Path) -> Path:
    return project / "qa" / "scenarios"


def runs_folder(project: Path) -> Path:
    return project / "qa" / "runs"


def a_report() -> BugReport:
    return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())


def a_scenario() -> QaScenario:
    return QaScenario.model_validate(FleetContract(ContractName.SCENARIO).example())


def build_project(project: Path) -> Path:
    """Write a ledger file, its scenario and its script below ``project``."""
    BugLedger(ledger_folder(project)).write(a_report())
    ScenarioStore(scenarios_folder(project)).write(a_scenario())
    script = project / SCRIPT
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text("print('a sample script')\n", encoding="utf-8")
    return project


def a_failing_attempt(evidence: Sequence[str] = ("response.txt",)) -> ScriptAttempt:
    return ScriptAttempt.model_validate(
        {
            "scenario": SCENARIO_ID,
            "passed": False,
            "failed-then": 0,
            "outcome": "line-added",
            "evidence": list(evidence),
        }
    )


def a_passing_attempt() -> ScriptAttempt:
    return ScriptAttempt.model_validate({"scenario": SCENARIO_ID, "passed": True, "outcome": "line-refused"})


def a_run(
    project: Path,
    runner: Optional[ScriptRunner] = None,
    environment: bool = False,
    flaky_history: Sequence[bool] = (),
    fingerprint: str = FINGERPRINT,
    runs: Optional[Path] = None,
    local: bool = False,
) -> QaReplayRun:
    return QaReplayRun(
        project,
        ledger_folder(project),
        scenarios_folder(project),
        runs if runs else runs_folder(project),
        fingerprint,
        BUILD,
        runner=runner,
        environment=environment,
        flaky_history=flaky_history,
        today=TODAY,
        local=local,
    )


def ledger_report(project: Path) -> BugReport:
    report = BugLedger(ledger_folder(project)).read(FINGERPRINT)
    assert report is not None
    return report


def ledger_bytes(project: Path) -> bytes:
    return BugLedger(ledger_folder(project)).path(FINGERPRINT).read_bytes()


def project_files(project: Path) -> Dict[str, bytes]:
    return {path.relative_to(project).as_posix(): path.read_bytes() for path in project.rglob("*") if path.is_file()}
