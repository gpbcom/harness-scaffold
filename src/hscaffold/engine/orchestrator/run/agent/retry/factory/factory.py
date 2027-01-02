from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.agent.retry.retry import AgentRetry
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class AgentRetryFactory(RunnableFactory[AgentRetry]):
    """Factory that builds the agent of one task, with its one retry.

    Attributes:
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        request (AgentRequest): The request of the first run.
        worktree (Optional[Worktree]): The worktree of the task, if it has one.
        recorder (Optional[JournalRecorder]): The journal of the run the throttle waits are written to, if any.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        adapter: AiToolAdapter,
        request: AgentRequest,
        worktree: Optional[Worktree] = None,
        recorder: Optional[JournalRecorder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            request (AgentRequest): The request of the first run.
            worktree (Optional[Worktree]): The worktree of the task, if it has one.
            recorder (Optional[JournalRecorder]): The journal of the run, nothing is recorded when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.adapter = adapter
        self.request = request
        self.worktree = worktree
        self.recorder = recorder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> AgentRetry:
        """Build a new agent with its retry.

        Returns:
            AgentRetry: A new run, not started.
        """
        self.logger.debug("Creating the agent retry of %s.", self.request.task_id)
        return AgentRetry(self.adapter, self.request, self.worktree, recorder=self.recorder)
