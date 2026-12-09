from __future__ import annotations

import copy
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.config.harness_config_file import HarnessConfigFile

Runner = Callable[..., Tuple[int, str, str]]
DataFactory = Callable[[], Dict[str, JsonValue]]
ConfigWriter = Callable[..., Path]
TreeReader = Callable[[Path], Dict[str, bytes]]


@pytest.fixture(autouse=True)
def git_is_installed() -> None:
    if shutil.which("git") is None:
        pytest.skip("git is not on the PATH of this machine.")


@pytest.fixture
def console_script() -> str:
    found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
    if found is None:
        found = shutil.which("hscaffold", path=str(Path(sys.executable).parent))
    if found is None:
        pytest.skip("The console script hscaffold is not installed.")
    return found


@pytest.fixture
def run(console_script: str, tmp_path_factory: pytest.TempPathFactory) -> Runner:
    home = tmp_path_factory.mktemp("home")

    def runner(cwd: Path, *arguments: str) -> Tuple[int, str, str]:
        environment = {key: value for key, value in os.environ.items() if key != "NO_COLOR"}
        environment.update({"HOME": str(home), "USERPROFILE": str(home)})
        result = subprocess.run(
            [console_script, *arguments],
            cwd=cwd,
            env=environment,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=900,
        )
        return result.returncode, result.stdout, result.stderr

    return runner


@pytest.fixture
def harness_data() -> DataFactory:
    base: Dict[str, JsonValue] = {
        "project": {"name": "demo-project", "description": "A project replayed by the end-to-end tests"},
        "languages": ["python"],
        "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {name: True for name in ("tickets", "specs", "board", "rules", "qa")},
    }
    return lambda: copy.deepcopy(base)


@pytest.fixture
def write_harness(harness_data: DataFactory) -> ConfigWriter:
    def writer(folder: Path, data: Optional[Dict[str, JsonValue]] = None) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "harness.yaml"
        if data is None:
            file = HarnessConfigFile()
            file.write(file.validate(harness_data()), path)
        else:
            path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return path

    return writer


@pytest.fixture
def tree_of() -> TreeReader:
    def reader(root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    return reader
