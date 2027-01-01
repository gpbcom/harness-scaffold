from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin

SKILL_BODIES: Dict[str, str] = {
    "check-links": "Open each link of the documentation and report the broken ones.\n",
    "deploy-service": "Run the deployment target of the repository, then report its output.\n",
    "write-notes": "Write one line per change since the last tag.\n",
}
SKILL_PACKS: Dict[str, List[str]] = {
    "docs-skills": ["check-links"],
    "release-skills": ["deploy-service", "write-notes"],
}
HOOK_PACKS: Dict[str, List[Dict[str, JsonValue]]] = {
    "audit": [{"name": "audit-changes", "event": "before-tool", "command": "make audit", "timeout-s": 7}],
    "quality": [
        {"name": "lint-check", "event": "before-tool", "matcher": ["shell"], "command": "make lint", "timeout-s": 30},
        {"name": "format-notes", "event": "after-edit", "command": "make format", "timeout-s": 5},
        {"name": "run-tests", "event": "agent-end", "command": "make test", "timeout-s": 600},
        {"name": "greet-team", "event": "session-start", "command": "make hello", "timeout-s": 1},
    ],
}
SERVERS: List[Dict[str, JsonValue]] = [
    {
        "name": "docs-search",
        "command": "npx",
        "args": ["-y", "docs-search@1.2.0"],
        "env": ["DOCS_TOKEN"],
        "tools": ["search", "fetch"],
    },
    {"name": "web-index", "url": "https://mcp.example.invalid/mcp"},
]
SERVER_PACK = "search-servers"


def a_config(adapter_id: str) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": adapter_id, "scope": "project"}],
    }
    return HarnessConfigFile().validate(data)


def a_skill_description(name: str) -> str:
    return f"Does the {name} task. Use when asked for it."


def a_skill_text(name: str) -> str:
    return f"---\nname: {name}\ndescription: {a_skill_description(name)}\n---\n\n{SKILL_BODIES[name]}"


def _write(folder: Path, name: str, text: str) -> None:
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _pinned(root: Path, kind: PackKind, name: str, checkout: Path) -> PackPin:
    store = PackStore(root)
    content_hash = store.hash_of(checkout)
    store.place(kind, name, checkout, lambda: None)
    return PackPin(
        kind=kind,
        name=name,
        source=f"https://example.invalid/team/{name}",
        version="1.2.0",
        engine=">=0.1",
        signature=PackPin.UNSIGNED,
        hash=content_hash,
    )


def a_project(folder: Path) -> Path:
    """Make a project whose lock and store hold two skill, two hook, one server and one rule pack."""
    root = folder / "project"
    root.mkdir()
    checkouts = folder / "checkouts"
    pins: List[PackPin] = []
    for pack, names in SKILL_PACKS.items():
        for name in names:
            _write(checkouts / pack, f"skills/{name}/SKILL.md", a_skill_text(name))
        pins.append(_pinned(root, PackKind.SKILL, pack, checkouts / pack))
    for pack, hooks in HOOK_PACKS.items():
        _write(checkouts / pack, "hooks.yaml", yaml.safe_dump({"hooks": hooks}, sort_keys=False))
        pins.append(_pinned(root, PackKind.HOOK, pack, checkouts / pack))
    _write(checkouts / SERVER_PACK, "servers.yaml", yaml.safe_dump({"servers": SERVERS}, sort_keys=False))
    pins.append(_pinned(root, PackKind.MCP_SERVER, SERVER_PACK, checkouts / SERVER_PACK))
    _write(checkouts / "team-rules", "README.md", "The rules of the team.\n")
    pins.append(_pinned(root, PackKind.RULE, "team-rules", checkouts / "team-rules"))
    PackLockFile().write(root, PackLock(packs=pins))
    return root
