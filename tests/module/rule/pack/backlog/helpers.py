from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import yaml
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile

RULE_ID = "RULE-1"
FORBIDDEN = "forbidden"
UNRUNNABLE = "no-such-tool-for-hscaffold {file}"


def a_config(
    languages: Optional[List[str]] = None, rules_dir: Optional[str] = None, pages_dir: Optional[str] = None
) -> HarnessConfig:
    section: Dict[str, JsonValue] = {}
    if rules_dir is not None:
        section["dir"] = rules_dir
    if pages_dir is not None:
        section["pages-dir"] = pages_dir
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": list(languages if languages is not None else ["python"]),
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    if section:
        data["rules"] = section
    return HarnessConfig.model_validate(data)


def settings_of(config: HarnessConfig) -> RulesConfig:
    return config.rules if config.rules is not None else RulesConfig()


def a_definition(
    rule_id: str = RULE_ID,
    severity: RuleSeverity = RuleSeverity.WARNING,
    command: Optional[str] = None,
    paths: Optional[List[str]] = None,
    languages: Optional[List[str]] = None,
) -> RuleDefinition:
    if command is None:
        enforcer: Dict[str, JsonValue] = {
            "kind": "pattern",
            "what": "Refuses the forbidden word.",
            "pattern": {"expression": FORBIDDEN},
        }
    else:
        enforcer = {"kind": "command", "what": "Runs a tool.", "command": {"line": command}}
    return RuleDefinition.model_validate(
        {
            "id": rule_id,
            "scope": {"paths": paths if paths is not None else ["**"], "languages": languages or []},
            "severity": severity.value,
            "examples": {"broken": "x/broken.txt", "clean": "x/clean.txt"},
            "enforcers": [enforcer],
        }
    )


def a_report(definition: RuleDefinition, retired: bool = False) -> RuleReport:
    entry = RuleEntry(id=definition.id, title="A rule", statement="Keep it clean.", retired=retired)
    return RuleReport(entries=[entry], definitions=[definition], registry_path="registry.yaml")


def write(root: Path, relative: str, text: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def write_backlog(root: Path, config: HarnessConfig, files: List[str], rule_id: str = RULE_ID) -> Path:
    path = RuleBacklogFile(root).path(settings_of(config), rule_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump({"rule": rule_id, "files": files}, sort_keys=False)
    path.write_bytes(text.encode("utf-8"))
    return path


def backlog_of(root: Path, config: HarnessConfig, rule_id: str = RULE_ID) -> Optional[RuleBacklog]:
    return RuleBacklogFile(root).read(settings_of(config), rule_id)
