from __future__ import annotations

from pathlib import Path

import pytest

from tests.module.spec.generation.agent.stand_in_tool import StandInGenerationTool


@pytest.fixture
def calls(tmp_path: Path) -> Path:
    """Give the file where the stand-in agents write their lines, outside the project."""
    return tmp_path / "calls.txt"


@pytest.fixture
def tool(calls: Path) -> StandInGenerationTool:
    """Give a stand-in AI tool whose agents behave well."""
    return StandInGenerationTool(calls)
