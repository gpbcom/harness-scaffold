from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class RecordingAdapter(StandInAiToolAdapter):
    """A stand-in adapter whose headless command runs a small script, and that keeps each request it runs."""

    def __init__(self, script: str = "print('{}')", executable: Optional[str] = None) -> None:
        super().__init__(script=script, executable=executable)
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return super()._headless_command(executable, request, model)
