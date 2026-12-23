from __future__ import annotations

# Standard library imports
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.module.ticket.approval.record.record import ApprovalRecord
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from tests.module.lifecycle.identity.team_host import TeamHost

TOKEN = "ghp_SECRETTOKEN0123456789"
EMAIL = "ben.hale@example.com"
LOGINS = {"ana": "ana-martin", "ben": "ben-hale", "rita": "rita-ford"}
PEOPLE: List[Dict[str, JsonValue]] = [
    {"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]},
    {"id": "ben", "name": "Ben Hale", "git-account": "ben-hale", "roles": ["developer"]},
    {"id": "rita", "name": "Rita Ford", "git-account": "rita-ford", "roles": ["release-manager"]},
]
ROLES: List[JsonValue] = [{"name": "lead"}, {"name": "developer"}, {"name": "release-manager"}]
APPROVERS: Dict[str, JsonValue] = {"plan": ["lead"], "push": ["lead"], "release": ["release-manager"]}
HASH = "sha256:" + "ab" * 32


def a_config(
    folder: Path,
    team: bool = True,
    people: Optional[List[Dict[str, JsonValue]]] = None,
    approvers: Optional[Dict[str, JsonValue]] = None,
) -> HarnessConfig:
    """Load a harness.yaml under ``folder``, whose team is ana, ben and rita unless ``team`` is false."""
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    if team:
        data["team"] = {
            "people": [*(PEOPLE if people is None else people)],
            "roles": ROLES,
            "approvers": APPROVERS if approvers is None else approvers,
        }
    path = folder / "harness.yaml"
    path.write_text(json.dumps(data), encoding="utf-8")
    return HarnessConfigFile().load(path)


def a_console(agent: bool = False) -> TerminalConsole:
    """Build a plain console whose probe environment holds a token, and ``HSCAFFOLD_AGENT`` when ``agent`` is true."""
    environment = {"NO_COLOR": "1", "GH_TOKEN": TOKEN, "GIT_AUTHOR_EMAIL": EMAIL}
    if agent:
        environment["HSCAFFOLD_AGENT"] = "1"
    probe = ModeProbe(environment=environment, stdout=io.StringIO(), stdin=io.StringIO(""), non_interactive=True)
    return TerminalConsole(probe=probe)


def a_host(person: str) -> TeamHost:
    """Build the stand-in host whose credential belongs to ``person``."""
    account = GitAccount.model_validate({"login": LOGINS[person], "kind": "person"})
    return TeamHost.holding(current=account, accounts=True)(GitConfig.model_validate({"host": "github"}))


def a_guard(
    root: Path, person: str, config: HarnessConfig, agent: bool = False, host: Optional[TeamHost] = None
) -> ApprovalGuard:
    """Build the guard on ``root``, called by ``person``."""
    return ApprovalGuard(root, config, console=a_console(agent), adapter=host if host else a_host(person))


def a_record(
    person: str = "ana",
    role: str = "lead",
    kind: str = "plan",
    subject: str = "T6.11",
    subject_hash: str = HASH,
    at: Optional[datetime] = None,
) -> ApprovalRecord:
    """Build a record of an approval given by ``person``."""
    return ApprovalRecord.model_validate(
        {
            "kind": kind,
            "subject": subject,
            "person": person,
            "role": role,
            "at": at if at else datetime(2026, 12, 3, 10, 42, 0, tzinfo=UTC),
            "account": LOGINS[person],
            "subject-hash": subject_hash,
        }
    )
