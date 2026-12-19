from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

import pytest
import yaml
from pydantic import JsonValue


def frozen_build(tmp_path: Path) -> Path:
    configured = os.environ.get("HSCAFFOLD_FROZEN_BUILD")
    if not configured:
        pytest.skip("HSCAFFOLD_FROZEN_BUILD is unset: the frozen build is tested in the freeze job only.")
    root = Path(__file__).resolve().parents[4]
    copy = tmp_path / "build"
    shutil.copytree((root / configured).resolve(), copy)
    return copy


def git_folder(tmp_path: Path) -> Path:
    git = shutil.which("git")
    if git is None:
        pytest.skip("git is not on the PATH of this machine.")
    if sys.platform == "win32":
        folder = Path(git).parent
        if list(folder.glob("python*")):
            pytest.skip("The folder of git.exe holds a Python, which the run must not find.")
        return folder
    folder = tmp_path / "git-folder"
    folder.mkdir()
    (folder / "git").symlink_to(git)
    return folder


def environment(folders: List[Path], home: Path) -> Dict[str, str]:
    result = {
        "PATH": os.pathsep.join(str(folder) for folder in folders),
        "NO_COLOR": "1",
        "TERM": "dumb",
        "COLUMNS": "120",
        "HOME": str(home),
    }
    if sys.platform == "win32":
        result["USERPROFILE"] = str(home)
        for name in ("SYSTEMROOT", "TEMP", "TMP"):
            if name in os.environ:
                result[name] = os.environ[name]
    assert shutil.which("python", path=result["PATH"]) is None
    assert shutil.which("python3", path=result["PATH"]) is None
    return result


def executable(build: Path, name: str) -> Path:
    return build / (f"{name}.exe" if sys.platform == "win32" else name)


def run(program: Path, arguments: List[str], cwd: Path, env: Dict[str, str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(program), *arguments],
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=900,
    )


def tree(root: Path) -> Dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }


def write_sample(folder: Path) -> Path:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo-project", "description": "A project replayed by the end-to-end tests"},
        "languages": ["python"],
        "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {name: True for name in ("tickets", "specs", "board", "rules", "qa")},
    }
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "harness.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path
