from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class StandInSecondTool(StandInWorkerAdapter):
    """The second stand-in AI tool of a routed run, a working agent that keeps what it ran.

    Attributes:
        ID (ClassVar[str]): ``second-tool``.
        DISPLAY_NAME (ClassVar[str]): ``Second Stand-in Tool``.
        TOOL_NAME (ClassVar[str]): The name of ``ai-tools`` it stands in for.
        logger (Logger): Logger instance.
    """

    ID: ClassVar[str] = "second-tool"
    DISPLAY_NAME: ClassVar[str] = "Second Stand-in Tool"
    TOOL_NAME: ClassVar[str] = "codex"

    def __init__(
        self,
        folder: Path,
        checkout: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        executable: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(folder, checkout, tasks, steps)
        self.logger = logger if logger else getLogger(__name__)
        if executable is not None:
            self.executable = executable

    def served(self) -> List[Tuple[str, str]]:
        """Give the task id and the tier of every request, in order."""
        return [(request.task_id, request.tier.value) for request in self.requests]
