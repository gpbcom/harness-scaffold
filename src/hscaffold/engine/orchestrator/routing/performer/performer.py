from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional

# First-party imports
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep


class RoutedStepPerformer(StepPerformer):
    """Gives each agent step of a workflow pack its routed tool, then hands the step on.

    Attributes:
        routing (AgentRouting): The routing that names the tool of each agent kind.
        inner (Optional[StepPerformer]): What performs each step afterwards, ``None`` when nothing does.
        tools (Dict[str, str]): The tool of each step performed that has an agent kind, by step name.
        logger (Logger): Logger of the performer.

    Notes:
        - **It changes neither the step nor the pack**, so it never changes a control (BR-F5-12).
    """

    def __init__(
        self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the performer of one routed run.

        Args:
            routing (AgentRouting): The routing that names the tool of each agent kind.
            inner (Optional[StepPerformer]): What performs each step afterwards, ``None`` when nothing does.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.routing = routing
        self.inner = inner
        self.tools: Dict[str, str] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self, step: WorkflowStep) -> None:
        """Record the tool of an agent step, then hand the step to the inner performer.

        Args:
            step (WorkflowStep): The step to perform.

        Raises:
            SERoutingToolMissingError: When the step's agent kind has no tool, or its tool has no adapter.

        Notes:
            - The adapter is resolved first, so a missing one stops the step before anything is done.
        """
        if step.agent_kind:
            self.routing.adapter_for(step.agent_kind)
            tool = self.routing.tool_for(step.agent_kind)
            self.tools[step.name] = tool
            self.logger.info("The step %s runs the %s agent on %s.", step.name, step.agent_kind.value, tool)
        else:
            self.logger.debug("The step %s runs no agent.", step.name)
        if self.inner:
            await self.inner.perform(step)
