from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class AgentRunRequestBuilder:
    """Turn a task into the request of one agent run.

    Attributes:
        KIND_TIERS (ClassVar[Dict[AgentKind, AgentTier]]): The tier each agent kind runs on (BR-F5-10).
        READ_ONLY_KINDS (ClassVar[FrozenSet[AgentKind]]): The kinds that only read and search.
        READ_ONLY_TOOLS (ClassVar[Tuple[AgentTool, ...]]): The tools of a read-only kind.
        EDITING_TOOLS (ClassVar[Tuple[AgentTool, ...]]): The tools of every other kind.
        logger (Logger): The logger of the class.
    """

    KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]] = {
        AgentKind.PLANNER: AgentTier.STRONG,
        AgentKind.REVIEWER: AgentTier.STRONG,
        AgentKind.EFFICIENCY_ANALYST: AgentTier.STRONG,
        AgentKind.IMPLEMENTER: AgentTier.MID,
        AgentKind.TEST_WRITER: AgentTier.MID,
        AgentKind.FRONTEND_IMPLEMENTER: AgentTier.MID,
        AgentKind.INTEGRATOR: AgentTier.MID,
        AgentKind.TICKET_WRITER: AgentTier.MID,
        AgentKind.EXPLAINER: AgentTier.MID,
        AgentKind.DOC_WRITER: AgentTier.LIGHT,
        AgentKind.SCRIBE: AgentTier.LIGHT,
        AgentKind.VERIFIER: AgentTier.LIGHT,
        AgentKind.RUNNER: AgentTier.LIGHT,
    }
    READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})
    READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)
    EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (
        AgentTool.READ,
        AgentTool.SEARCH,
        AgentTool.EDIT,
        AgentTool.WRITE,
        AgentTool.SHELL,
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def tier_for(self, kind: AgentKind) -> AgentTier:
        """Return the tier an agent kind runs on.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            AgentTier: The tier of the kind.
        """
        tier = self.KIND_TIERS[kind]
        self.logger.debug("Kind %s runs on tier %s.", kind.value, tier.value)
        return tier

    def tools_for(self, kind: AgentKind) -> List[AgentTool]:
        """Return the tools an agent kind may use.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            List[AgentTool]: A new list, read and search only for a read-only kind.
        """
        if kind in self.READ_ONLY_KINDS:
            self.logger.debug("Kind %s is read-only.", kind.value)
            return list(self.READ_ONLY_TOOLS)
        self.logger.debug("Kind %s may edit.", kind.value)
        return list(self.EDITING_TOOLS)

    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest:
        """Build the request of one agent run.

        Args:
            task_id (str): The identifier of the task.
            kind (AgentKind): The agent kind.
            prompt (str): The instruction given to the agent.
            worktree (str): The folder the agent works in.
            timeout_s (int): The time the run may take, in seconds.

        Returns:
            AgentRequest: The request for the kind's tier and tools.
        """
        request = AgentRequest(
            task_id=task_id,
            tier=self.tier_for(kind),
            prompt=prompt,
            tools=self.tools_for(kind),
            worktree=worktree,
            timeout_s=timeout_s,
        )
        self.logger.info("Built the request of task %s, kind %s, tier %s.", task_id, kind.value, request.tier.value)
        return request
