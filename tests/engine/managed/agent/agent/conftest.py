from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue


@pytest.fixture
def project_root(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    return root


@pytest.fixture
def write_extension(project_root: Path) -> Callable[[str, Dict[str, JsonValue]], Path]:
    def write(file_name: str, content: Dict[str, JsonValue]) -> Path:
        folder = project_root / ".hscaffold" / "agent-packs"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{file_name}.yaml"
        path.write_text(yaml.safe_dump(content, sort_keys=False), encoding="utf-8", newline="\n")
        return path

    return write
