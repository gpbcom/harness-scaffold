from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import yaml
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.model.module.qa.scenario.answer.rule.rule import ScenarioRuleAnswer
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.scenario.run.run import ScenarioCompileRun
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from tests.module.qa.scenario.run.stand_in_agent import StandInCompilerAgent

PREVIOUS = "1.0"
CURRENT = "1.1"
UNCHANGED = "UC-F1-04"
CHANGED = "UC-F1-05"
ADDED = "UC-F1-06"
LATER = "UC-F1-07"
ALL_IDS = [UNCHANGED, CHANGED, ADDED, LATER]
PERSONA = "field-technician"
CHECKSUM = "a" * 64


def build_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def write_specs(folder: Path, texts: Dict[str, str]) -> Path:
    pages = folder / "f01-sample" / "use-cases"
    pages.mkdir(parents=True, exist_ok=True)
    for spec_id, text in texts.items():
        name = f"{spec_id.lower()}-sample-page.md"
        (pages / name).write_text(f"# {spec_id} Sample page\n\n{text}\n", encoding="utf-8")
    return folder


def write_manifest(path: Path, release: str, delivers: List[str], later: Optional[Dict[str, str]] = None) -> Path:
    data: Dict[str, JsonValue] = {"release": release, "build": f"build-{release}", "spec-checksum": CHECKSUM}
    data["delivers"] = list(delivers)
    data["later"] = dict(later) if later else {}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def write_personas(folder: Path) -> Path:
    data = FleetContract(ContractName.PERSONA).example().model_dump(mode="json", exclude_unset=True)
    data["id"] = PERSONA
    data["spec-refs"] = [UNCHANGED, CHANGED, ADDED]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{PERSONA}.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return folder


def scenario_mapping(spec_id: str, title: str, refused: bool = False) -> Dict[str, JsonValue]:
    data = FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True)
    data["title"] = title
    data["persona"] = PERSONA
    data["spec-refs"] = [spec_id]
    data["then"] = [f"The line is refused ({spec_id})" if refused else f"The line is accepted ({spec_id})"]
    return data


def rule_answer(spec_id: str, rule: str, forbids: bool = False) -> ScenarioRuleAnswer:
    negative = None
    if forbids:
        refused = scenario_mapping(spec_id, f"{rule} is refused", refused=True)
        negative = [JsonEntry(key=key, value=value) for key, value in refused.items()]
    held = scenario_mapping(spec_id, f"{rule} holds")
    positive = [JsonEntry(key=key, value=value) for key, value in held.items()]
    return ScenarioRuleAnswer(rule=rule, forbids=forbids, positive=positive, negative=negative)


def answer_for(spec_id: str, rules: Optional[List[str]] = None, forbids: Optional[List[str]] = None) -> ScenarioAnswer:
    names = rules if rules is not None else [f"R-{spec_id}-A"]
    refusing = forbids if forbids is not None else []
    return ScenarioAnswer(rules=[rule_answer(spec_id, name, name in refusing) for name in names])


def ambiguity_for(spec_id: str) -> ScenarioAmbiguity:
    return ScenarioAmbiguity(
        question="Is the line refused or only flagged?", spec_refs=[spec_id], options=["refused", "flagged"]
    )


def default_answers(spec_ids: List[str]) -> Dict[str, ScenarioAnswer]:
    return {spec_id: answer_for(spec_id) for spec_id in spec_ids}


def sample_project(root: Path) -> Dict[str, Path]:
    previous_texts = {UNCHANGED: "The line is added.", CHANGED: "The line is added once."}
    current_texts = {
        UNCHANGED: "The line is added.",
        CHANGED: "The line is added once, and twice is refused.",
        ADDED: "The line is removed.",
        LATER: "The line is moved.",
    }
    return {
        "specs": write_specs(root / "specs", current_texts),
        "previous-specs": write_specs(root / "previous-specs", previous_texts),
        "manifest": write_manifest(
            root / "manifests" / "1.1.yaml", CURRENT, [UNCHANGED, CHANGED, ADDED], {LATER: "1.2"}
        ),
        "previous-manifest": write_manifest(root / "manifests" / "1.0.yaml", PREVIOUS, [UNCHANGED, CHANGED]),
        "personas": write_personas(root / "personas"),
        "scenarios": root / "scenarios",
    }


def seed_previous(scenarios: Path) -> None:
    store = ScenarioStore(scenarios)
    for number, spec_id in enumerate([UNCHANGED, CHANGED], start=1):
        data = scenario_mapping(spec_id, f"Previous {spec_id}")
        data["id"] = f"SC-{PREVIOUS}-{spec_id}-{number:02d}"
        data["release"] = PREVIOUS
        data["status"] = "accepted"
        data["script"] = f"qa/scripts/{PREVIOUS}/test_{number:02d}.py"
        scenario = FleetContract(ContractName.SCENARIO).load(data, "seed", ALL_IDS)
        assert isinstance(scenario, QaScenario)
        store.write(scenario)


def previous_ids() -> List[str]:
    return [f"SC-{PREVIOUS}-{UNCHANGED}-01", f"SC-{PREVIOUS}-{CHANGED}-02"]


def build_run(
    project: Dict[str, Path],
    agent: StandInCompilerAgent,
    scenarios: Optional[Path] = None,
    first_release: bool = False,
    failure_limit_pct: Optional[int] = None,
) -> ScenarioCompileRun:
    return ScenarioCompileRun(
        build_config(),
        project["specs"],
        project["manifest"],
        project["personas"],
        scenarios if scenarios else project["scenarios"],
        previous_manifest=None if first_release else project["previous-manifest"],
        previous_spec_folder=None if first_release else project["previous-specs"],
        agent=agent,
        failure_limit_pct=failure_limit_pct,
    )


def tree(root: Path) -> Dict[str, bytes]:
    if not root.exists():
        return {}
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}
