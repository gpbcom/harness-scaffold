from __future__ import annotations

# Standard library imports
import sys
from logging import Logger
from typing import ClassVar, Dict, FrozenSet, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from tests.engine.orchestrator.run.agent.stand_in_output import StandInOutputReader


class StandInFirstTool(AiToolAdapter[StandInOutputReader]):
    """An adapter whose availability is set by its constructor, with no catalogue and models of its own."""

    ID: ClassVar[str] = "first-tool"
    DISPLAY_NAME: ClassVar[str] = "First Tool"
    EXECUTABLE: ClassVar[str] = sys.executable
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)

    def __init__(self, installed: bool = True, headless: bool = True, logger: Optional[Logger] = None) -> None:
        super().__init__(logger=logger)
        self.installed = installed
        self.headless = headless
        self.checks = 0
        self.output_reader = StandInOutputReader()

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f"{name}.md"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return self._headless([executable], request, request.prompt)

    def _tier_models(self) -> Dict[AgentTier, str]:
        return {AgentTier.STRONG: "first-big", AgentTier.MID: "first-mid", AgentTier.LIGHT: "first-small"}

    async def check_available(self) -> ToolAvailability:
        self.checks += 1
        return ToolAvailability(installed=self.installed, headless=self.installed and self.headless)
