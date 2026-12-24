from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class RecordingAdapter(StandInAiToolAdapter):
    """A stand-in adapter that keeps each request it is asked to run."""

    DRAFT_SCRIPT: ClassVar[str] = 'print(\'{"delivers": "- The models.", "criteria": "- They validate."}\')'

    def __init__(self, script: str = DRAFT_SCRIPT) -> None:
        super().__init__(script=script)
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return super()._headless_command(executable, request, model)


def config_of(tools: List[Dict[str, JsonValue]]) -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": tools,
        }
    )


@pytest.fixture
def config() -> HarnessConfig:
    return config_of([{"id": "claude-code", "scope": "project"}])


@pytest.fixture
def config_without_tools() -> HarnessConfig:
    return config_of([])


@pytest.fixture
def config_with_two_tools() -> HarnessConfig:
    return config_of([{"id": "codex", "scope": "project"}, {"id": "claude-code", "scope": "project"}])


@pytest.fixture
def template(tmp_path: Path) -> Path:
    path = tmp_path / "template.md"
    path.write_text("Write the plan of {{ticket}} with {{topic}}.", encoding="utf-8")
    return path


@pytest.fixture
def echo_script() -> str:
    return "import sys, json\nprint(json.dumps({'delivers': sys.stdin.read(), 'criteria': '- It reads.'}))"
