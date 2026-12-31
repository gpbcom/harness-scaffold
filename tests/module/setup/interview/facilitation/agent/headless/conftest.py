from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class RecordingInterviewerAdapter(StandInAiToolAdapter):
    """The stand-in adapter, which keeps the request of each run.

    Attributes:
        requests (List[AgentRequest]): The request of each run that built its command.
    """

    def __init__(self, executable: Optional[str] = None) -> None:
        super().__init__(executable=executable)
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return super()._headless_command(executable, request, model)


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))
    return folder


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = (tmp_path / "project").resolve()
    root.mkdir()
    return root


@pytest.fixture
def config() -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "gemini", "scope": "project"}],
            "modules": {"tickets": True},
        }
    )


@pytest.fixture
def adapter() -> RecordingInterviewerAdapter:
    return RecordingInterviewerAdapter()


@pytest.fixture
def missing_adapter(tmp_path: Path) -> RecordingInterviewerAdapter:
    return RecordingInterviewerAdapter(executable=str(tmp_path / "no-such-tool"))
