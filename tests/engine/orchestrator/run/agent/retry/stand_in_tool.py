from __future__ import annotations

# Standard library imports
import sys
from logging import Logger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInEndingAdapter(StandInAiToolAdapter):
    """An adapter whose tool is ``stand_in_ending.py``, which ends out of turns or out of context, or answers.

    Attributes:
        SCRIPT (Path): The script the tool runs as a child process.
        counter (Path): The file in which the script counts its runs, beside its ``.prompts`` file.
        mode (str): ``turns-once``, ``context-once``, ``turns-always`` or ``answer``.
    """

    SCRIPT = Path(__file__).with_name("stand_in_ending.py")

    def __init__(self, counter: Path, mode: str, logger: Optional[Logger] = None) -> None:
        super().__init__(logger=logger)
        self.counter = counter
        self.mode = mode

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        arguments = [sys.executable, str(self.SCRIPT), str(self.counter), self.mode]
        return self._headless(arguments, request, request.prompt)
