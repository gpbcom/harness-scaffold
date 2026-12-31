from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.adoption.inference.inference.inference import ConventionInference
from tests.module.adoption.inference.fake.tool import StandInTool
from tests.module.adoption.inference.inference.helpers import a_project, an_inference


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return a_project(tmp_path / "project")


@pytest.fixture
def tool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StandInTool:
    stand_in = StandInTool(tmp_path / "tool")
    monkeypatch.setenv(StandInTool.PLAN_VARIABLE, str(stand_in.plan_file))
    return stand_in


@pytest.fixture
def inference(project: Path, tool: StandInTool, tmp_path: Path) -> ConventionInference:
    return an_inference(project, tool.executable, tmp_path / "state")
