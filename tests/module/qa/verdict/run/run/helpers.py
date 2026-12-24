from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence

from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.enums import MissionOutcome
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.verdict.run.run import JudgeRun
from tests.module.qa.verdict.run.stand_in_agent import CannedTriageAgent
from tests.module.qa.verdict.stand_in_runner import ScriptedRunner

RELEASE = "1.1"
RUN_KEY = "7c21e0a94b1f"
RUN_ID = f"{RELEASE}-{RUN_KEY}-a1"
CHECKSUM = "a" * 64
DELIVERED_A = "UC-F1-04"
DELIVERED_B = "UC-F1-05"
DELIVERED_C = "UC-F1-06"
LATER = "UC-F1-07"
ALL_IDS = [DELIVERED_A, DELIVERED_B, DELIVERED_C, LATER]
TECHNICIAN = "field-technician"
CLERK = "office-clerk"
GUARD = "night-guard"
SCENARIO_A = f"SC-{RELEASE}-{DELIVERED_A}-01"
SCENARIO_B = f"SC-{RELEASE}-{DELIVERED_B}-02"
QUOTE = "The line is refused"


def build_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def build_persona(persona_id: str, spec_refs: List[str], status: str = "approved") -> QaPersona:
    data = FleetContract(ContractName.PERSONA).example().model_dump(mode="json", exclude_unset=True)
    data["id"] = persona_id
    data["spec-refs"] = list(spec_refs)
    data["status"] = status
    persona = FleetContract(ContractName.PERSONA).load(data, "seed", ALL_IDS)
    assert isinstance(persona, QaPersona)
    return persona


def build_personas(clerk_status: str = "approved") -> List[QaPersona]:
    return [
        build_persona(TECHNICIAN, [DELIVERED_A]),
        build_persona(CLERK, [DELIVERED_B], clerk_status),
        build_persona(GUARD, [LATER]),
    ]


def build_scenario(scenario_id: str, persona: str, spec_id: str, severity: str) -> QaScenario:
    data = FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True)
    data["id"] = scenario_id
    data["title"] = f"Check {spec_id}"
    data["persona"] = persona
    data["release"] = RELEASE
    data["spec-refs"] = [spec_id]
    data["then"] = [f"The line is refused ({spec_id})"]
    data["severity-if-failed"] = severity
    data["status"] = "accepted"
    data["script"] = f"qa/scripts/{RELEASE}/test_{scenario_id}.py"
    scenario = FleetContract(ContractName.SCENARIO).load(data, "seed", ALL_IDS)
    assert isinstance(scenario, QaScenario)
    return scenario


def build_scenarios() -> List[QaScenario]:
    return [
        build_scenario(SCENARIO_A, TECHNICIAN, DELIVERED_A, "S1"),
        build_scenario(SCENARIO_B, CLERK, DELIVERED_B, "S3"),
    ]


def build_manifest() -> ReleaseManifest:
    data: Dict[str, JsonValue] = {
        "release": RELEASE,
        "build": f"build-{RELEASE}",
        "spec-checksum": CHECKSUM,
        "delivers": [DELIVERED_A, DELIVERED_B, DELIVERED_C],
        "later": {LATER: "1.2"},
    }
    return ReleaseManifest.model_validate(data)


def build_record(status: str = "completed", degraded: bool = False) -> RunRecord:
    data: Dict[str, JsonValue] = {
        "run-id": RUN_ID,
        "run-key": RUN_KEY,
        "run-input": {
            "release": RELEASE,
            "build": f"build-{RELEASE}",
            "spec-checksum": CHECKSUM,
            "fleet-version": "1.0",
            "seed": "seed-1",
        },
        "attempt": 1,
        "status": status,
        "degraded": degraded,
    }
    if status == "aborted-isolation":
        data["reason"] = "canary-found"
    return RunRecord.model_validate(data)


def passing(scenario: str, outcome: str = "accepted") -> ScriptAttempt:
    return ScriptAttempt.model_validate({"scenario": scenario, "passed": True, "outcome": outcome})


def failing(scenario: str, outcome: str = "refused") -> ScriptAttempt:
    return ScriptAttempt.model_validate(
        {"scenario": scenario, "passed": False, "failed-then": 0, "outcome": outcome, "evidence": ["shots/one.png"]}
    )


def agent_finding(finding_id: str, scenario: Optional[str] = None) -> TriageCandidate:
    return TriageCandidate.model_validate(
        {
            "id": finding_id,
            "source": "agent",
            "persona": TECHNICIAN,
            "scenario": scenario,
            "spec-refs": [DELIVERED_A],
            "evidence": ["notes/finding.md"],
        }
    )


def answer_for(candidate: str, kind: str = "bug", severity: str = "S1", impact: str = "high") -> TriageAnswer:
    data: Dict[str, JsonValue] = {"candidate": candidate, "kind": kind, "impact": impact}
    if kind == "bug":
        data["severity"] = severity
        data["spec-refs"] = [DELIVERED_A]
        data["quote"] = QUOTE
    return TriageAnswer.model_validate(data)


def default_missions() -> Dict[str, MissionOutcome]:
    return {TECHNICIAN: MissionOutcome.SUCCEEDED, CLERK: MissionOutcome.SUCCEEDED}


def passing_attempts() -> List[ScriptAttempt]:
    return [passing(SCENARIO_A), passing(SCENARIO_B)]


def build_run(
    folder: Path,
    runner: ScriptedRunner,
    agent: CannedTriageAgent,
    attempts: Optional[Sequence[ScriptAttempt]] = None,
    findings: Sequence[TriageCandidate] = (),
    missions: Optional[Mapping[str, MissionOutcome]] = None,
    workarounds: Sequence[str] = (),
    history: Optional[Mapping[str, Sequence[bool]]] = None,
    record: Optional[RunRecord] = None,
    clerk_status: str = "approved",
) -> JudgeRun:
    return JudgeRun(
        build_config(),
        record if record else build_record(),
        folder,
        attempts if attempts is not None else passing_attempts(),
        findings,
        build_scenarios(),
        build_personas(clerk_status),
        build_manifest(),
        missions if missions is not None else default_missions(),
        runner,
        workarounds=workarounds,
        flaky_history=history,
        agent=agent,
    )


def judge(run: JudgeRun) -> JudgeRun:
    asyncio.run(run.execute())
    return run
