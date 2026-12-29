from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.runner.commit.commit import CommitRun
from hscaffold.module.qa.runner.export.export import SpecExport
from hscaffold.module.qa.runner.run.key.key import RunKey
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from hscaffold.module.qa.verdict.store.store import VerdictStore
from tests.e2e.qa.runner.run.helpers import a_sample, shipped_settings, stand_in_path

COMMIT = "0123456789abcdef0123456789abcdef01234567"
RELEASE = "commit-0123456789ab"
ADDRESS = "http://127.0.0.1:9"
BUILD = "build-77"
CONTRACT = "http://127.0.0.1:9/contract"
FLEET_VERSION = "fleet-1"
SEED = "seed-1"
CONTAINER_COMMAND = ["run-fleet", "--quiet"]
BASELINE_RUN = "commit-ffffffffffff-aaaaaaaaaaaa-a1"
KNOWN_FINGERPRINT = "bug-1111111111111111"
PLANTED_FINGERPRINT = "bug-2222222222222222"
DELIVERED_ID = "SC-1.3-TECH-0001"
CITING_ID = "SC-1.4-TECH-0002"
OTHER_ID = "SC-1.4-TECH-0003"


def marker_path(tmp_path: Path) -> Path:
    return tmp_path / "environment-started.json"


def environment_command(tmp_path: Path, mode: str = "serve", contract: str = CONTRACT) -> List[str]:
    stand_in = Path(__file__).resolve().parents[1] / "stand_in_environment.py"
    return [sys.executable, str(stand_in), str(marker_path(tmp_path)), ADDRESS, BUILD, contract, mode]


def a_config(qa_module: bool = True, qa: Optional[Dict[str, JsonValue]] = None) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {"qa": qa_module},
    }
    if qa is not None:
        data["qa"] = qa
    return HarnessConfig.model_validate(data)


def a_qa_config(tmp_path: Path, mode: str = "serve", contract: str = CONTRACT) -> HarnessConfig:
    command: List[JsonValue] = [str(item) for item in environment_command(tmp_path, mode, contract)]
    return a_config(qa={"build-environment": command})


def a_scenario(scenario_id: str, release: str, spec_id: str) -> QaScenario:
    return QaScenario.model_validate(
        {
            "id": scenario_id,
            "title": "A closed order refuses new lines",
            "kind": "rule",
            "persona": "field-technician",
            "release": release,
            "spec-refs": [spec_id],
            "rule-refs": ["R-A1-07"],
            "fixtures": ["company-small"],
            "clock": "2027-03-02T09:30:00+01:00",
            "surface": "gui",
            "given": ["The work order is closed"],
            "when": ["The technician adds a line"],
            "then": [f"The new line is refused ({spec_id})"],
            "oracle": "state",
            "severity-if-failed": "S1",
            "ambiguity": None,
            "script": "qa/scripts/test_sc.py",
            "status": "candidate",
        }
    )


def a_project(tmp_path: Path) -> Path:
    a_sample(tmp_path)
    ticket = tmp_path / "docs" / "tickets" / "T1.01" / "TICKET.md"
    ticket.parent.mkdir(parents=True)
    ticket.write_text("# T1.01\n\n- [UC-A1-04](../../specs/uc-01.md)\n", encoding="utf-8")
    store = ScenarioStore(tmp_path / "scenarios")
    store.write(a_scenario(DELIVERED_ID, "1.3", "UC-A9-01"))
    store.write(a_scenario(CITING_ID, "1.4", "UC-A1-04"))
    store.write(a_scenario(OTHER_ID, "1.4", "UC-A1-05"))
    return tmp_path


def a_commit_run(
    tmp_path: Path,
    config: HarnessConfig,
    settings: Optional[RunnerSettings] = None,
    baseline_run: Optional[str] = None,
) -> CommitRun:
    return CommitRun(
        config=config,
        commit=COMMIT,
        project=tmp_path,
        specs=tmp_path / "docs" / "specs",
        code=tmp_path / "code",
        runs=tmp_path / "runs",
        scenarios=tmp_path / "scenarios",
        ledger=tmp_path / "ledger",
        ticket=tmp_path / "docs" / "tickets" / "T1.01" / "TICKET.md",
        delivered=["1.3"],
        settings=settings if settings else shipped_settings(),
        fleet_version=FLEET_VERSION,
        seed=SEED,
        command=CONTAINER_COMMAND,
        current="1.4",
        baseline_run=baseline_run,
        runtime=[sys.executable, str(stand_in_path())],
        start_timeout_s=60.0,
    )


def expected_input(tmp_path: Path) -> RunInput:
    checksum = SpecExport(shipped_settings().code_extensions).checksum(tmp_path / "docs" / "specs")
    return RunInput.model_validate(
        {
            "release": RELEASE,
            "build": BUILD,
            "spec-checksum": checksum,
            "fleet-version": FLEET_VERSION,
            "seed": SEED,
        }
    )


def expected_run_id(tmp_path: Path) -> str:
    return RunKey().run_id(expected_input(tmp_path), 1)


def a_planted_verdict(tmp_path: Path, status: str, degraded: bool = False) -> Path:
    persona = {"pass-with-findings": "usable-with-workarounds", "blocked": "not-usable"}.get(status, "usable")
    verdict = RunVerdict.model_validate(
        {
            "run-id": expected_run_id(tmp_path),
            "run-key": RunKey().compute(expected_input(tmp_path)),
            "script-results": [],
            "persona-verdicts": {"field-technician": persona},
            "provisional": [],
            "release-status": status,
            "degraded": degraded,
            "counts": {},
            "coverage": {"covered": 1, "delivered": 1},
        }
    )
    return VerdictStore().write(tmp_path / "planted", verdict)


def a_bug_report(tmp_path: Path, fingerprint: str, runs: List[str]) -> None:
    report = BugReport.model_validate(
        {
            "fingerprint": fingerprint,
            "kind": "bug",
            "severity": "S3",
            "persona": "field-technician",
            "spec-refs": ["UC-A1-04"],
            "quote": "A closed order refuses new lines",
            "expected": "The new line is refused",
            "actual": "The new line is added",
            "steps": ["Add a line to a closed order"],
            "scenario": CITING_ID,
            "rule-refs": ["R-A1-07"],
            "evidence": ["qa/evidence/response.txt"],
            "script": "qa/scripts/test_sc.py",
            "occurrences": [{"run": run, "build": BUILD, "date": "2027-03-02"} for run in runs],
            "replay": f"hscaffold qa replay {fingerprint}",
            "state": "reported",
        }
    )
    BugLedger(tmp_path / "ledger").write(report)


def container_arguments(tmp_path: Path, run_id: str) -> List[str]:
    path = tmp_path / "runs" / run_id / "output" / "arguments.json"
    return [str(item) for item in json.loads(path.read_text(encoding="utf-8"))]


def environment_marker(tmp_path: Path) -> Dict[str, str]:
    return {key: str(value) for key, value in json.loads(marker_path(tmp_path).read_text(encoding="utf-8")).items()}


def run_folders(tmp_path: Path) -> List[Path]:
    runs = tmp_path / "runs"
    return sorted(path for path in runs.iterdir() if path.is_dir()) if runs.exists() else []
