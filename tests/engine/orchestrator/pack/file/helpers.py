from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import yaml
from pydantic import JsonValue

ENGINE_VERSION = "0.1.0"


def smallest_steps() -> List[Dict[str, JsonValue]]:
    return [
        {"name": "checks", "kind": "run-gate"},
        {"name": "code-review", "kind": "stop-for-person"},
        {"name": "finish", "kind": "commit-and-publish"},
    ]


def smallest_pack(name: str = "tiny", engine: str = ">=0.1") -> Dict[str, JsonValue]:
    steps: List[JsonValue] = [*smallest_steps()]
    return {"name": name, "version": "1", "engine": engine, "steps": steps}


def smallest_pack_without_step(step_name: str) -> Dict[str, JsonValue]:
    steps: List[JsonValue] = [step for step in smallest_steps() if step["name"] != step_name]
    return {**smallest_pack(), "steps": steps}


def write_pack(folder: Path, data: Dict[str, JsonValue], file_name: str = "tiny") -> Path:
    path = folder / f"{file_name}.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path
