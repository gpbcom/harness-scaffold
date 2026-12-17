from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


@pytest.fixture
def harness_config() -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )


@pytest.fixture
def stand_in_executable() -> str:
    return sys.executable


@pytest.fixture
def missing_executable(tmp_path: Path) -> str:
    return str(tmp_path / "missing-tool")


@pytest.fixture
def agent_request(tmp_path: Path) -> AgentRequest:
    return AgentRequest(
        task_id="K01",
        tier=AgentTier.MID,
        prompt="Do the work.",
        worktree=str(tmp_path),
        timeout_s=60,
    )
