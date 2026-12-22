from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TriageStandInAdapter(StandInAiToolAdapter):
    """A stand-in adapter that prints a fixed structured answer per run, and keeps each request it runs.

    The first run prints the first answer, the second run the second one, and any later run the last one.
    """

    def __init__(self, answers: Optional[Sequence[Dict[str, JsonValue]]] = None) -> None:
        super().__init__()
        self.answers: List[Dict[str, JsonValue]] = [dict(answer) for answer in answers] if answers else [{}]
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        index = min(len(self.requests), len(self.answers) - 1)
        self.requests.append(request)
        answer = dict(self.answers[index])
        answer.setdefault("status", "done")
        self.script = f"import json\nprint(json.dumps(json.loads({json.dumps(json.dumps(answer))})))"
        return super()._headless_command(executable, request, model)
