from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import NEWER, WORKFLOW_NAME, publish, workflow_text

BASE_RANGE = f"{WORKFLOW_NAME}@>=1,<3"
OWN_TURNS = 70
OWN_ROUNDS = 3
# The offered base raises the plan's turn limit, so only OWN_PLAN overlaps with it.
OWN_PLAN: Dict[str, JsonValue] = {"operation": "change", "key": "plan", "fields": {"max-turns": OWN_TURNS}}
OWN_REVIEW: Dict[str, JsonValue] = {"operation": "change", "key": "review", "fields": {"rounds": OWN_ROUNDS}}


def extension_path(root: Path) -> Path:
    return root / ".hscaffold" / "workflows" / f"{WORKFLOW_NAME}.yaml"


def write_extension(root: Path, changes: List[Dict[str, JsonValue]]) -> bytes:
    """The team's extension of the pinned pack of its own name, made against version 1.0.0."""
    data: Dict[str, JsonValue] = {
        "name": WORKFLOW_NAME,
        "version": "1",
        "engine": ">=0.1",
        "extends": BASE_RANGE,
        "base": "1.0.0",
        "changes": list(changes),
    }
    path = extension_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(yaml.safe_dump(data, sort_keys=False).encode("utf-8"))
    return path.read_bytes()


def read_extension(root: Path) -> Dict[str, JsonValue]:
    return yaml.safe_load(extension_path(root).read_text(encoding="utf-8"))


def changed_fields(root: Path) -> Dict[str, JsonValue]:
    """The fields the extension file changes, by step."""
    changes = read_extension(root)["changes"]
    assert isinstance(changes, list)
    return {str(change["key"]): change["fields"] for change in changes if isinstance(change, dict)}


def offer_without(source: LocalSource, step: str) -> None:
    """Offer a newer version of the base that no longer holds one step."""
    data = yaml.safe_load(workflow_text(WORKFLOW_NAME, "2"))
    data["steps"] = [item for item in data["steps"] if item["name"] != step]
    publish(source, PackKind.WORKFLOW, WORKFLOW_NAME, yaml.safe_dump(data, sort_keys=False), NEWER)
