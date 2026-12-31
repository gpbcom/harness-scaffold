from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.module.lifecycle.workflow.extension.extension import WorkflowExtension
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import ENGINE, NEWER, pin_of

ANY_VERSION = ">=1,<3"


def extensions(root: Path) -> WorkflowExtension:
    return WorkflowExtension(root, ENGINE)


def a_change(key: str, **fields: JsonValue) -> Dict[str, JsonValue]:
    return {"operation": "change", "key": key, "fields": dict(fields)}


def an_added_step(key: str, after: str, agent_kind: str = "reviewer") -> Dict[str, JsonValue]:
    fields: Dict[str, JsonValue] = {"name": key, "kind": "run-agent", "agent-kind": agent_kind, "tier": "strong"}
    return {"operation": "add", "key": key, "after": after, "fields": fields}


def extension_data(
    name: str,
    extends: str = "default@>=1,<2",
    changes: Optional[List[Dict[str, JsonValue]]] = None,
    version: str = "1",
) -> Dict[str, JsonValue]:
    return {
        "name": name,
        "version": version,
        "engine": ">=0.1",
        "extends": extends,
        "base": "1",
        "changes": [*(changes or [])],
    }


def write_file(root: Path, name: str, content: bytes) -> Path:
    path = root / ".hscaffold" / "workflows" / f"{name}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def write_data(root: Path, data: Dict[str, JsonValue], filed_as: Optional[str] = None) -> Path:
    name = filed_as if filed_as else str(data["name"])
    return write_file(root, name, yaml.safe_dump(data, sort_keys=False).encode("utf-8"))


def write_extension(
    root: Path,
    name: str,
    extends: str = "default@>=1,<2",
    changes: Optional[List[Dict[str, JsonValue]]] = None,
    version: str = "1",
) -> Path:
    return write_data(root, extension_data(name, extends, changes, version))


def an_offer(root: Path, source: LocalSource, kind: PackKind, name: str) -> PackChange:
    preview = run(PackSource(root, ENGINE).preview(kind, source.url, NEWER))
    return PackChange(preview=preview, current=pin_of(root, kind, name))
