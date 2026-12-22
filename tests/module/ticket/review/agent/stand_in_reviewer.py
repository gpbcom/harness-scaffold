from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInReviewerAdapter(StandInAiToolAdapter):
    """A stand-in AI tool that starts a real process and answers, in turn, each scripted JSON answer.

    Attributes:
        REVIEWER_SCRIPT (ClassVar[str]): The Python source of the process.
        SCENARIO_NAME (ClassVar[str]): The name of the scenario file in ``folder``.
        COUNTER_NAME (ClassVar[str]): The name of the counter file in ``folder``.
        folder (Path): The folder of the scenario and the counter.
        requests (List[AgentRequest]): Every request the adapter was asked to run, in order.
        logger (Logger): Logger instance.
    """

    SCENARIO_NAME: ClassVar[str] = "answers.json"
    COUNTER_NAME: ClassVar[str] = "count.txt"
    REVIEWER_SCRIPT: ClassVar[str] = """\
import json, sys
from pathlib import Path

folder = Path(sys.argv[1])
answers = json.loads((folder / sys.argv[2]).read_text(encoding="utf-8"))
sys.stdin.read()
counter = folder / sys.argv[3]
number = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
counter.write_text(str(number + 1), encoding="utf-8")
print(json.dumps(answers[min(number, len(answers) - 1)]))
"""

    def __init__(self, folder: Path, answers: List[JsonValue], logger: Optional[Logger] = None) -> None:
        super().__init__(script=self.REVIEWER_SCRIPT)
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder
        self.requests: List[AgentRequest] = []
        folder.mkdir(parents=True, exist_ok=True)
        (folder / self.SCENARIO_NAME).write_text(json.dumps(answers, ensure_ascii=False), encoding="utf-8")

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return self._headless(
            [executable, "-c", self.script, str(self.folder), self.SCENARIO_NAME, self.COUNTER_NAME],
            request,
            request.prompt,
        )
