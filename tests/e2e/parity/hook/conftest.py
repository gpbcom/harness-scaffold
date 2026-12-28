from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A sample project of one Python package, with the rules and tickets modules on."""
    root = tmp_path.resolve() / "project"
    root.mkdir()
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {"rules": True, "tickets": True},
    }
    (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    return root


@pytest.fixture
def write() -> Callable[[Path, str, str], Path]:
    """Write a file below a folder, with its folders."""

    def make(root: Path, relative: str, text: str) -> Path:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        return target

    return make


@pytest.fixture
def git() -> Callable[..., str]:
    """Run Git in a folder with a local identity, so that no global configuration is needed."""
    program = shutil.which("git")
    if program is None:
        pytest.skip("git is not installed.")

    def call(cwd: Path, *arguments: str) -> str:
        identity = ["-c", "user.name=Tester", "-c", "user.email=tester@example.com", "-c", "commit.gpgsign=false"]
        result = subprocess.run(
            [program, *identity, *arguments],
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.stdout.strip()

    return call
