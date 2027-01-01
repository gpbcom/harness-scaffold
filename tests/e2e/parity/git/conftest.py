from __future__ import annotations

# Standard library imports
import asyncio
import io
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable, Dict, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.rule.hook.enums import HookMode
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.rule.hook.flow import HookFlow
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.core.git.sample_repository import SampleRepository
from tests.module.board.board.sample_roadmap import SampleRoadmap
from tests.module.board.move.stand_in_tool import StandInTool
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


@pytest.fixture(autouse=True)
def private_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the person's Git settings and agent variables out of the sample projects."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("COLUMNS", "200")
    monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)


@pytest.fixture
def git() -> Callable[..., str]:
    if shutil.which("git") is None:
        pytest.skip("git is not installed.")

    def run(cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def commit(git: Callable[..., str]) -> Callable[[Path, str, str], None]:
    def add(root: Path, name: str, message: str) -> None:
        (root / name).write_text(message + "\n", encoding="utf-8")
        git(root, "add", name)
        git(root, "commit", "-q", "-m", message)

    return add


@pytest.fixture
def remote(tmp_path: Path) -> Path:
    return tmp_path / "remote.git"


@pytest.fixture
def project(tmp_path: Path, remote: Path, git: Callable[..., str], commit: Callable[[Path, str, str], None]) -> Path:
    """A repository on ``develop``, with ``main``, a ``harness.yaml`` and a bare ``origin`` holding both."""
    root = SampleRepository().create(tmp_path)
    git(root, "config", "commit.gpgsign", "false")
    git(root, "branch", "-M", "main")
    harness = (
        "project:\n  name: demo\nlanguages: [python]\n"
        "git:\n  host: plain\n  main-branch: main\n  development-branch: develop\n"
        "project-management:\n  tool: none\nai-tools:\n  - {id: claude-code, scope: project}\n"
    )
    (root / "harness.yaml").write_text(harness, encoding="utf-8")
    git(root, "add", "harness.yaml")
    git(root, "commit", "-q", "-m", "Configure the harness")
    git(root, "switch", "-q", "-c", "develop")
    git(tmp_path, "init", "-q", "--bare", str(remote))
    git(root, "remote", "add", "origin", str(remote))
    git(root, "push", "-q", "origin", "main", "develop")
    return root


@pytest.fixture
def probe() -> TtyProbe:
    return TtyProbe()


@pytest.fixture
def console(probe: TtyProbe) -> TerminalConsole:
    return TerminalConsole(probe=probe)


@pytest.fixture
def board_project(tmp_path: Path, git: Callable[..., str]) -> Path:
    """A repository with a roadmap of two phases, on ``main``, with a ``develop`` branch and no board yet."""
    root = tmp_path / "board-project"
    root.mkdir()
    harness = (
        "project:\n  name: demo\nlanguages: [python]\ngit:\n  host: plain\n"
        "project-management:\n  tool: github-projects\nai-tools:\n  - {id: claude-code, scope: project}\n"
        "modules:\n  tickets: true\n  specs: true\n  board: true\n"
    )
    (root / "harness.yaml").write_text(harness, encoding="utf-8")
    SampleRoadmap().write(root)
    for arguments in (
        ["init", "-q", "-b", "main"],
        ["config", "user.name", "Sample Author"],
        ["config", "user.email", "sample@example.com"],
        ["config", "commit.gpgsign", "false"],
        ["add", "-A"],
        ["commit", "-q", "-m", "Start"],
        ["branch", "develop"],
    ):
        git(root, *arguments)
    return root


@pytest.fixture
def board_tool() -> StandInTool:
    return StandInTool()


@pytest.fixture
def created_board(board_project: Path, board_tool: StandInTool, console: TerminalConsole) -> Path:
    """The roadmap project once its board is created on the stand-in tool."""
    asyncio.run(BoardCreation(board_project, console=console, adapter=board_tool).create())
    return board_project


@pytest.fixture
def pipeline() -> str:
    """The GitHub pipeline the engine renders for a sample project."""
    data: Dict[str, JsonValue] = {
        "project": {"name": "sample"},
        "languages": ["python"],
        "git": {"host": "github", "main-branch": "main", "development-branch": "develop", "rebase-after-merge": True},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    step = CiStep(name="check", arguments=["make", "test"], tool_versions=[], working_folder=".")
    packs = StandInPackSet([StepPack("python", [step])])
    files = PipelineRender(AdapterLookup(), packs).render(HarnessConfigFile().validate(data))
    return "\n".join(file.text for file in files)


@pytest.fixture
def run_hook() -> Callable[[str, Dict[str, JsonValue]], Tuple[ExitCode, str]]:
    """Call a hook of the engine as Claude Code does, and give its exit code and what it wrote for the tool."""

    def call(name: str, event: Dict[str, JsonValue]) -> Tuple[ExitCode, str]:
        out, err = io.StringIO(), io.StringIO()
        flow = HookFlow(source=io.StringIO(json.dumps(event)), out=out, err=err)
        code = flow.answer(name, False, "claude-code", HookMode.LOCAL)
        return code, out.getvalue() + err.getvalue()

    return call
