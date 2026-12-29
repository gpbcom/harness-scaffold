from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.brief.planted_tool import PlantedTool


@pytest.fixture(
    params=["claude-code", "codex", "gemini", "cursor", "opencode", "antigravity"],
    ids=["claude-code", "codex", "gemini", "cursor", "opencode", "antigravity"],
)
def tool_name(request: pytest.FixtureRequest) -> str:
    name: str = request.param
    return name


@pytest.fixture
def left_out_adapters() -> Dict[str, str]:
    return {"agents-md": "it is the common instruction layer and has no headless mode"}


@pytest.fixture
def record_path(tmp_path: Path) -> Path:
    return tmp_path / "record.jsonl"


@pytest.fixture
def planted_adapter(
    tool_name: str, tmp_path: Path, record_path: Path, monkeypatch: pytest.MonkeyPatch
) -> AiToolAdapter:
    monkeypatch.setenv("PYTHONPATH", str(Path(__file__).resolve().parents[3]))
    monkeypatch.setenv(PlantedTool.RECORD_VARIABLE, str(record_path))
    monkeypatch.setenv(PlantedTool.TOOL_VARIABLE, tool_name)
    adapter_type = Registry().get(RegistryKind.AI_TOOL, tool_name)
    assert issubclass(adapter_type, AiToolAdapter)
    code = "import sys; from tests.contract.brief.planted_tool import PlantedTool; PlantedTool().main(sys.argv[1:])"
    folder = tmp_path / "bin"
    folder.mkdir()
    if sys.platform == "win32":
        launcher = folder / f"{adapter_type.EXECUTABLE}.cmd"
        launcher.write_text(f'@echo off\r\n"{sys.executable}" -c "{code}" %*\r\n', encoding="utf-8")
    else:
        launcher = folder / adapter_type.EXECUTABLE
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c "{code}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    adapter: AiToolAdapter = adapter_type(executable=str(launcher))
    return adapter


@pytest.fixture
def git_output(monkeypatch: pytest.MonkeyPatch) -> Callable[..., str]:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test Person")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "person@example.invalid")

    def run(folder: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=folder, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout

    return run


@pytest.fixture
def remote_folder(tmp_path: Path, git_output: Callable[..., str]) -> Path:
    folder = tmp_path / "remote.git"
    folder.mkdir()
    git_output(folder, "init", "--quiet", "--bare", "--initial-branch=main")
    return folder


@pytest.fixture
def worktree_folder(tmp_path: Path, remote_folder: Path, git_output: Callable[..., str]) -> Path:
    folder = tmp_path / "worktree"
    folder.mkdir()
    git_output(folder, "init", "--quiet", "--initial-branch=main")
    (folder / "README.md").write_text("# Project\n", encoding="utf-8")
    git_output(folder, "add", "README.md")
    git_output(folder, "commit", "--quiet", "-m", "Start")
    git_output(folder, "remote", "add", "origin", str(remote_folder))
    git_output(folder, "push", "--quiet", "origin", "main")
    return folder
