from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentNotDone,
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.adoption.screen.answer.answer import DrawingAnswer
from hscaffold.module.adoption.screen.spec.exception import SEDrawingAgentFailedError, SEDrawingWriteRefusedError


class DrawingAgent:
    """The call through which one read-only agent draws the specification of one screen.

    Attributes:
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        FAILED_ACTION (ClassVar[str]): The action of a failed agent.
        WRITE_ACTION (ClassVar[str]): The action of a refused write.
        root (Path): The project root the agent works in.
        routing (Optional[AgentRouting]): The routing, or ``None`` to build it from the configuration.
        throttle (Optional[MachineThrottle]): The throttle of the call, or ``None`` for the call's own.
        credit (Optional[CreditCheck]): The credit check of the call, or ``None`` for the call's own.
        journal (Optional[CallJournal]): The journal of the call, or ``None`` for the project's.
        logger (Logger): The logger of the class.

    Notes:
        - **The brief, the prompt and the answer are never logged.**
        - The engine writes the page, never the agent: the one-shot call refuses a run that writes.
    """

    KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER
    FAILED_ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
    WRITE_ACTION: ClassVar[str] = (
        "Undo the change, keep the project unchanged during the drawing, and run the command again."
    )

    def __init__(
        self,
        root: Path,
        routing: Optional[AgentRouting] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            root (Path): The project root the agent works in.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            throttle (Optional[MachineThrottle]): The throttle of the call, the call's own when ``None``.
            credit (Optional[CreditCheck]): The credit check of the call, the call's own when ``None``.
            journal (Optional[CallJournal]): The journal of the call, the project's when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.routing = routing
        self.throttle = throttle
        self.credit = credit
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]:
        """Pick the AI coding tool that draws the screens.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[AiToolAdapter]: The adapter the screen drawer is routed to, ``None`` when there is none.
        """
        routing = self.routing if self.routing else AgentRouting(config)
        try:
            adapter = routing.adapter_for(self.KIND)
        except SERoutingToolMissingError as error:
            self.logger.debug("No AI tool draws the screens: %s.", type(error).__name__)
            return None
        self.logger.debug("Using the adapter of %s.", adapter.ID)
        return adapter

    async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str:
        """Run one read-only agent and return the page it answers.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            task_id (str): The identifier of the task.
            brief (str): The filled brief.

        Returns:
            str: The page of the typed answer, stripped.

        Raises:
            SEDrawingWriteRefusedError: When the agent changed its throwaway area.
            SEDrawingAgentFailedError: When the run fails, does not finish or answers no page.
        """
        call = OneShotAgentFactory(
            self.KIND,
            task_id,
            brief,
            DrawingAnswer,
            config,
            self.root,
            routing=self.routing,
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        failed = AsyncCallGuard(
            SEDrawingAgentFailedError,
            cause=f"The agent of {task_id} failed.",
            action=self.FAILED_ACTION,
            mapped=(SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable),
        )
        not_done = AsyncCallGuard(
            SEDrawingAgentFailedError,
            cause=f"The agent of {task_id} did not finish.",
            action=self.FAILED_ACTION,
            mapped=(SEAgentNotDone,),
        )
        no_page = AsyncCallGuard(
            SEDrawingAgentFailedError,
            cause=f"The agent of {task_id} answered no page.",
            action=self.FAILED_ACTION,
            mapped=(SEAgentAnswerInvalid,),
        )
        written = AsyncCallGuard(SEDrawingWriteRefusedError, action=self.WRITE_ACTION, mapped=(SEAgentWriteRefused,))
        self.logger.debug("Asking the agent of %s.", task_id)
        await written(no_page(not_done(failed(call.execute))))()
        if call.answer is None:
            self.logger.error("The agent of %s answered no page.", task_id)
            raise SEDrawingAgentFailedError(f"The agent of {task_id} answered no page.", self.FAILED_ACTION)
        self.logger.info("The agent of %s is done.", task_id)
        return call.answer.page
