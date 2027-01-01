from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Union

# First-party imports
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.pin.pin import PackPin

Files = Dict[str, Union[str, bytes]]

MANIFEST = "hscaffold-pack.yaml"
HASH = "sha256:" + "ab" * 32

HOOKS = """\
hooks:
  - name: lint-edited
    event: after-edit
    matcher: [edit, write]
    command: ruff check .
    timeout-s: 30
"""

SERVERS = """\
servers:
  - name: docs-search
    command: npx
    args: [docs-search@1.0.0]
    env: [DOCS_TOKEN]
    tools: [search]
"""


def skill_text(name: str, body: str = "Ship the release notes.") -> str:
    description = "Deploys the service. Use when the person asks for a deployment."
    return f"---\nname: {name}\ndescription: {description}\n---\n{body}\n"


def skill_files() -> Files:
    return {
        MANIFEST: "kind: skill\nname: ops\nengine: '>=0.1'\n",
        "README.md": "# Ops skills\n",
        "LICENSE": "Terms of the pack.\n",
        "skills/deploy/SKILL.md": skill_text("deploy"),
        "skills/deploy/notes.md": "# Notes\n",
        "skills/deploy/reference/steps.md": "# Steps\n",
        "skills/audit/SKILL.md": skill_text("audit"),
    }


def hook_files() -> Files:
    return {
        MANIFEST: "kind: hook\nname: lint\nengine: '>=0.1'\n",
        "README.md": "# Lint hooks\n",
        "LICENCE": "Terms of the pack.\n",
        "hooks.yaml": HOOKS,
    }


def server_files() -> Files:
    return {
        MANIFEST: "kind: mcp-server\nname: docs\nengine: '>=0.1'\n",
        "README.md": "# Docs server\n",
        "servers.yaml": SERVERS,
    }


def build(folder: Path, files: Files) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    return folder


def listed(folder: Path) -> List[str]:
    return PackStore(folder).files(folder)


def pin(kind: str) -> PackPin:
    return PackPin.model_validate(
        {
            "kind": kind,
            "name": "ops",
            "source": "https://example.com/team/packs.git",
            "version": "1.2.0",
            "engine": ">=0.1",
            "signature": "unsigned",
            "hash": HASH,
        }
    )
