from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.model.module.mcp.progress.progress import TicketProgress
from hscaffold.module.mcp.tool.tool import McpTool


class StandInTool(McpTool):
    """A real tool that records the arguments it is given and answers a fixed progress."""

    OPERATION: ClassVar[McpOperation] = McpOperation.PROGRESS_REPORT
    OUTPUT_MODEL: ClassVar[Type[BaseModel]] = TicketProgress

    def __init__(self) -> None:
        super().__init__()
        self.received: List[McpToolArguments] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def of(operation: McpOperation) -> StandInTool:
        """Build a stand-in of the given operation."""
        return type("OperationStandInTool", (StandInTool,), {"OPERATION": operation})()

    async def answer(self, arguments: McpToolArguments) -> TicketProgress:
        self.received.append(arguments)
        return TicketProgress.model_validate(
            {
                "ticket": arguments.ticket or "T1.01",
                "events": ["Wave 1 started.", "Wave 2 started."],
                "follow-ups": ["Document it."],
            }
        )
