from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Callable, List, Optional

import pytest

from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.models.config.ai_tools.enums import AiToolId
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.setup.interviews.interview import Interview
from hscaffold.terminal.consoles.console import TerminalConsole
from tests.lifecycle.tty import TtyProbe
from tests.setup.interviews.sample_source import SampleQuestionSource

ENGINE_VERSION = "1.2.3"
TODAY = date(2026, 12, 3)


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    return ScopeRoots(project=project, home=home)


@pytest.fixture
def probe() -> TtyProbe:
    return TtyProbe()


@pytest.fixture
def source() -> SampleQuestionSource:
    return SampleQuestionSource()


@pytest.fixture
def write_config(roots: ScopeRoots) -> Callable[..., None]:
    def write(tools: Optional[List[str]] = None) -> None:
        chosen = ["claude-code"] if tools is None else tools
        config = HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": tool, "scope": "project"} for tool in chosen],
            }
        )
        HarnessConfigFile().write(config, roots.project / "harness.yaml")

    return write


@pytest.fixture
def build(roots: ScopeRoots, probe: TtyProbe, source: SampleQuestionSource) -> Callable[..., Interview]:
    def make(with_source: bool = True, tool: Optional[AiToolId] = None) -> Interview:
        return Interview(
            roots,
            ENGINE_VERSION,
            tool,
            source if with_source else None,
            TODAY,
            console=TerminalConsole(probe=probe),
        )

    return make
