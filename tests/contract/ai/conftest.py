from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, List, Type

# Third-party imports
import pytest
from _pytest.python import Metafunc
from pydantic import JsonValue

# First-party imports
from hscaffold.adapter.ai.tool import AiToolAdapter
from hscaffold.model.config.harness.config.config import HarnessConfig
from hscaffold.model.registry.enums import RegistryKind
from hscaffold.model.run.agent.enums import AgentTier, AgentTool
from hscaffold.model.run.agent.request.request import AgentRequest
from hscaffold.registry.registry import Registry
from tests.contract.ai.fake.tool import FakeAiToolAdapter


def pytest_generate_tests(metafunc: Metafunc) -> None:
    if "adapter_class" not in metafunc.fixturenames:
        return
    registry = Registry()
    classes: List[Type[AiToolAdapter]] = [FakeAiToolAdapter]
    classes.extend(registry.get(RegistryKind.AI_TOOL, name) for name in registry.names(RegistryKind.AI_TOOL))
    metafunc.parametrize("adapter_class", classes, ids=[adapter.__name__ for adapter in classes])


@pytest.fixture
def harness_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


@pytest.fixture
def an_agent_request() -> Callable[[AgentTier, List[AgentTool]], AgentRequest]:
    def build(tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
        return AgentRequest(
            task_id="K01", tier=tier, prompt="Do the work.", tools=tools, worktree="worktree", timeout_s=60
        )

    return build


@pytest.fixture
def project_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


@pytest.fixture
def home_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder
