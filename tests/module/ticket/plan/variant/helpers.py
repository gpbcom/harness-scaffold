from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.file.file import ClaimFile

TICKET = "T1.01"
PERSON = "ana"
PROJECT_RULE = "RULE-1"
PACK_RULE = "PY-1"
PACK_RULE_OFF = "PY-2"
PERSONAL_RULE = "MINE-1"
PERSONAL_PACK = "mine"
PAGES = ".harness/rules/pages"


def a_project(root: Path) -> HarnessConfig:
    """Write a project with a ``harness.yaml`` and one rule page, and load its configuration."""
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "rules": {
            "pages-dir": PAGES,
            "packs": [
                {
                    "name": "acme",
                    "version": "1",
                    "source": "packs/acme",
                    "rules": [PACK_RULE],
                    "off": [{"rule": PACK_RULE_OFF, "reason": "Not used here."}],
                }
            ],
        },
    }
    a_file(root / "harness.yaml", yaml.safe_dump(data, sort_keys=False))
    a_file(root / PAGES / f"{PROJECT_RULE}.md", f"# {PROJECT_RULE}: A project rule\n")
    return HarnessConfigFile().load(root / "harness.yaml")


def a_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def a_brief(folder: Path, kind: str, text: str) -> Path:
    """Write the personal addition to the brief of one kind of agent."""
    return a_file(folder / "agents" / f"{kind}.md", text)


def a_pack(folder: Path, name: str = PERSONAL_PACK, code_review: bool = True) -> Path:
    """Write a personal workflow pack copied from the shipped ``default`` one, with or without its code review."""
    packs = AppConfigFile().find("workflow-pack")
    assert isinstance(packs, dict)
    default = packs["default"]
    assert isinstance(default, dict)
    data = dict(default)
    data["name"] = name
    if not code_review:
        steps = data["steps"]
        assert isinstance(steps, list)
        data["steps"] = [step for step in steps if not (isinstance(step, dict) and step["name"] == "code-review")]
    return a_file(folder / "packs" / f"{name}.yaml", yaml.safe_dump(data, sort_keys=False))


def a_rule(folder: Path, rule_id: str = PERSONAL_RULE) -> Path:
    """Write a rule file of the new rule format."""
    data: Dict[str, JsonValue] = {
        "id": rule_id,
        "scope": {"paths": ["src/**"], "languages": ["python"]},
        "severity": "warning",
        "examples": {"broken": f"examples/{rule_id}/broken.py", "clean": f"examples/{rule_id}/clean.py"},
        "enforcers": [{"kind": "command", "what": "The linter passes.", "command": {"line": "ruff check {file}"}}],
    }
    return a_file(folder / f"{rule_id}.yaml", yaml.safe_dump(data, sort_keys=False))


def a_hash(path: Path) -> str:
    return f"sha256:{sha256(path.read_bytes()).hexdigest()}"


def a_method(
    workflow: Optional[str] = None, overrides: Optional[str] = None, rules: Optional[List[str]] = None
) -> Dict[str, JsonValue]:
    """Give the ``method`` section of the personal settings, its unset keys left out."""
    listed: Optional[List[JsonValue]] = None if rules is None else list(rules)
    data: Dict[str, JsonValue] = {"workflow": workflow, "overrides-dir": overrides, "rules": listed}
    return {key: value for key, value in data.items() if value is not None}


def the_settings(home: Path, method: Dict[str, JsonValue]) -> PersonalSettingsFile:
    """Write the personal settings of the person at the machine."""
    settings = PersonalSettingsFile(home=home, environment={}, platform="linux")
    a_file(settings.path(), yaml.safe_dump({"team": {"me": PERSON}, "method": method}))
    return settings


def a_claim(root: Path) -> None:
    """Record the claim of the ticket by the person, from their verified account."""
    now = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
    record = ClaimRecord(
        ticket=TICKET,
        person=PERSON,
        verified=ClaimVerification.HOST_CREDENTIAL,
        claimed_at=now,
        last_activity_at=now,
    )
    ClaimFile(root).write(ClaimRegister(claims=[record]))


def the_tree(root: Path) -> Dict[str, Optional[bytes]]:
    """Give every file and folder below the root, a file with its bytes."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes() if path.is_file() else None for path in root.rglob("*")
    }
