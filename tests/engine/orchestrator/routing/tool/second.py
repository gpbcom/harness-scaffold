from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from tests.engine.orchestrator.routing.tool.first import StandInFirstTool


class StandInSecondTool(StandInFirstTool):
    """The second stand-in tool, with a provider of its own and another model on each tier."""

    ID: ClassVar[str] = "second-tool"
    DISPLAY_NAME: ClassVar[str] = "Second Tool"
    CATALOG_PROVIDER: ClassVar[str] = "second-provider"

    def _tier_models(self) -> Dict[AgentTier, str]:
        return {AgentTier.STRONG: "second-big", AgentTier.MID: "second-mid", AgentTier.LIGHT: "second-small"}
