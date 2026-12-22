from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from tests.module.board.board.creation.stand_in_tool import StandInTool
from tests.module.board.board.sample_roadmap import SampleRoadmap

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: {tool}
ai-tools:
  - {{id: claude-code, scope: project}}
modules:
  tickets: true
  specs: true
"""
ADAPTER_IDS = ["github-projects", "jira", "gitlab"]


@pytest.fixture(params=ADAPTER_IDS)
def adapter_id(request: pytest.FixtureRequest) -> str:
    return str(request.param)


@pytest.fixture
def make_root() -> Callable[..., Path]:
    def build(folder: Path, tool: str, roadmap: bool = True, unknown_prerequisite: bool = False) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "harness.yaml").write_text(HARNESS_YAML.format(tool=tool), encoding="utf-8")
        if roadmap:
            SampleRoadmap().write(folder, unknown_prerequisite=unknown_prerequisite)
        return folder

    return build


@pytest.fixture
def make_tool() -> Callable[..., StandInTool]:
    def build(
        adapter_id: str = "github-projects",
        fail_on_create: Optional[int] = None,
        refuse_access: bool = False,
    ) -> StandInTool:
        tool_class = type("StandInOfAdapter", (StandInTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})
        return tool_class(fail_on_create=fail_on_create, refuse_access=refuse_access)

    return build


@pytest.fixture
def root(tmp_path: Path, adapter_id: str, make_root: Callable[..., Path]) -> Path:
    return make_root(tmp_path / "project", adapter_id)


@pytest.fixture
def tool(adapter_id: str, make_tool: Callable[..., StandInTool]) -> StandInTool:
    return make_tool(adapter_id)


@pytest.fixture
def console() -> TerminalConsole:
    return TerminalConsole()
