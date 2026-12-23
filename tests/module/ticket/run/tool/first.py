from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter
from tests.module.ticket.run.tool.second import StandInSecondTool


class StandInFirstTool(StandInWorkerAdapter):
    """The first stand-in AI tool of a routed run, a working agent that keeps what it ran.

    Attributes:
        ID (ClassVar[str]): ``first-tool``.
        DISPLAY_NAME (ClassVar[str]): ``First Stand-in Tool``.
        TOOL_NAME (ClassVar[str]): The name of ``ai-tools`` it stands in for.
        logger (Logger): Logger instance.
    """

    ID: ClassVar[str] = "first-tool"
    DISPLAY_NAME: ClassVar[str] = "First Stand-in Tool"
    TOOL_NAME: ClassVar[str] = "claude-code"

    def __init__(
        self,
        folder: Path,
        checkout: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(folder, checkout, tasks, steps)
        self.logger = logger if logger else getLogger(__name__)

    @staticmethod
    def routing(first: AiToolAdapter, second: AiToolAdapter, routes: Dict[str, str]) -> AgentRouting:
        """Build a routing over both stand-ins, ``first`` being the first tool of ``ai-tools``."""
        names = [StandInFirstTool.TOOL_NAME, StandInSecondTool.TOOL_NAME]
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": name, "scope": "project"} for name in names],
            "modules": {"tickets": True},
        }
        if routes:
            data["orchestrator"] = {"routing": dict(routes)}
        adapters = dict(zip(names, [first, second], strict=True))
        return AgentRouting(HarnessConfig.model_validate(data), adapters=adapters)

    def served(self) -> List[Tuple[str, str]]:
        """Give the task id and the tier of every request, in order."""
        return [(request.task_id, request.tier.value) for request in self.requests]
