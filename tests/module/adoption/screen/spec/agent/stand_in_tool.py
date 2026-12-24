from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger
from typing import List, Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInDrawingTool(StandInAiToolAdapter):
    """An AI tool that answers a drawing run through a real process, and records the requests it was given.

    Attributes:
        answer (str): What the process prints.
        written (Optional[str]): A file the process writes, relative to its working folder.
        deleted (Optional[str]): A file the process deletes, relative to its working folder.
        sleep_s (int): How long the process waits before it answers, in seconds.
        requests (List[AgentRequest]): The requests the tool was given, in order.
    """

    def __init__(
        self,
        page: Optional[str] = "# Screen",
        status: Optional[str] = None,
        answer: Optional[str] = None,
        written: Optional[str] = None,
        deleted: Optional[str] = None,
        sleep_s: int = 0,
        executable: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(executable=executable, logger=logger)
        data = {key: value for key, value in (("page", page), ("status", status)) if value is not None}
        self.answer = answer if answer is not None else json.dumps(data)
        self.written = written
        self.deleted = deleted
        self.sleep_s = sleep_s
        self.requests: List[AgentRequest] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        lines = ["import pathlib, sys, time", "sys.stdin.read()", f"time.sleep({self.sleep_s})"]
        if self.written is not None:
            lines.append(f"target = pathlib.Path({self.written!r})")
            lines.append("target.parent.mkdir(parents=True, exist_ok=True)")
            lines.append("target.write_text('written by the agent', encoding='utf-8')")
        if self.deleted is not None:
            lines.append(f"pathlib.Path({self.deleted!r}).unlink()")
        lines.append(f"print({self.answer!r})")
        return self._headless([sys.executable, "-c", "\n".join(lines)], request, request.prompt)
