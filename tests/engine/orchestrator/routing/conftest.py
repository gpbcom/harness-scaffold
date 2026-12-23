from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Optional, Sequence

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.engine.orchestrator.routing.tool.first import StandInFirstTool
from tests.engine.orchestrator.routing.tool.second import StandInSecondTool


@pytest.fixture
def config_of() -> Callable[..., HarnessConfig]:
    """Give a builder of a configuration whose ``ai-tools`` lists ``gemini`` then ``codex``.

    ``gemini`` is served by the first stand-in and ``codex`` by the second: ``ai-tools`` accepts listed ids only.
    """

    def build(
        routing: Optional[Dict[str, str]] = None,
        tools: Sequence[str] = ("gemini", "codex"),
        with_orchestrator: bool = False,
    ) -> HarnessConfig:
        data = {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in tools],
            "modules": {"tickets": True},
        }
        if routing is not None:
            data["orchestrator"] = {"routing": dict(routing)}
        elif with_orchestrator:
            data["orchestrator"] = {"max-agents": 2}
        return HarnessConfig.model_validate(data)

    return build


@pytest.fixture
def adapters() -> Dict[str, AiToolAdapter]:
    return {"gemini": StandInFirstTool(), "codex": StandInSecondTool()}
