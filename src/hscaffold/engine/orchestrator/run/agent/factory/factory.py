from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.limit.throttle.setting.setting import ThrottleSettingsReader
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class AgentRunFactory(RunnableFactory[AgentRun]):
    """Factory that builds the run of one agent.

    Attributes:
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        request (AgentRequest): The request of the run.
        throttle (Optional[MachineThrottle]): The throttle given to every run, ``None`` to build one per run.
        recorder (Optional[JournalRecorder]): The journal of the run each throttle built here writes its waits to.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        adapter: AiToolAdapter,
        request: AgentRequest,
        throttle: Optional[MachineThrottle] = None,
        recorder: Optional[JournalRecorder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            request (AgentRequest): The request of the run.
            throttle (Optional[MachineThrottle]): The throttle of the runs, by default one built by ``create()``
                from the settings of the worktree.
            recorder (Optional[JournalRecorder]): The journal of the throttle ``create()`` builds, nothing is recorded
                when ``None``. A throttle that is given keeps its own.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.adapter = adapter
        self.request = request
        self.throttle = throttle
        self.recorder = recorder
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
        throttle = self.throttle
        if throttle is None:
            worktree = Path(self.request.worktree)
            throttle = MachineThrottle(
                ThrottleSettingsReader().read(worktree), repository=str(worktree.resolve()), recorder=self.recorder
            )
        return AgentRun(self.adapter, self.request, throttle)
