from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class AgentRunFactory(RunnableFactory[AgentRun]):
    """Factory that builds the run of one agent.

    Attributes:
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        request (AgentRequest): The request of the run.
        logger (Logger): Logger instance.
    """

    def __init__(self, adapter: AiToolAdapter, request: AgentRequest, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            request (AgentRequest): The request of the run.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.adapter = adapter
        self.request = request
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> AgentRun:
        """Build a new agent run.

        Returns:
            AgentRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating the agent run of %s with %s.", self.request.task_id, self.adapter.ID)
        return AgentRun(self.adapter, self.request)
