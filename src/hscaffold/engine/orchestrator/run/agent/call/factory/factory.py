from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Generic, Optional, Type

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.call import AnswerT, OneShotAgent
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT]):
    """Factory that builds a one-off agent call.

    Attributes:
        kind (AgentKind): The kind of agent asked.
        task (str): The task of the call.
        brief (str): The instruction given to the agent.
        answer_model (Type[AnswerT]): The model the structured answer is validated as.
        config (HarnessConfig): The validated ``harness.yaml``.
        project (Path): The project root, the main checkout.
        folder (Optional[Path]): The folder the agent works in, ``None`` for the project.
        ticket (Optional[str]): The ticket the call is made for.
        command (Optional[str]): The command that makes the call.
        routing (Optional[AgentRouting]): The routing given to every call.
        requests (Optional[AgentRunRequestBuilder]): The builder of requests given to every call.
        throttle (Optional[MachineThrottle]): The throttle given to every call.
        credit (Optional[CreditCheck]): The credit check given to every call.
        journal (Optional[CallJournal]): The journal given to every call.
        logger (Logger): The logger of the factory.

    Notes:
        - A collaborator left ``None`` is built by each call from its configuration.
        - Each call makes its own logger, so ``logger`` is the factory's alone.
    """

    def __init__(
        self,
        kind: AgentKind,
        task: str,
        brief: str,
        answer: Type[AnswerT],
        config: HarnessConfig,
        project: Path,
        folder: Optional[Path] = None,
        ticket: Optional[str] = None,
        command: Optional[str] = None,
        routing: Optional[AgentRouting] = None,
        requests: Optional[AgentRunRequestBuilder] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            kind (AgentKind): The kind of agent asked.
            task (str): The task of the call.
            brief (str): The instruction given to the agent.
            answer (Type[AnswerT]): The model of the answer.
            config (HarnessConfig): The validated ``harness.yaml``.
            project (Path): The project root, the main checkout.
            folder (Optional[Path]): The folder the agent works in, ``None`` for the project.
            ticket (Optional[str]): The ticket the call is made for.
            command (Optional[str]): The command that makes the call.
            routing (Optional[AgentRouting]): The routing, built from the configuration by default.
            requests (Optional[AgentRunRequestBuilder]): The builder of requests, the shipped one by default.
            throttle (Optional[MachineThrottle]): The throttle, built from the configuration by default.
            credit (Optional[CreditCheck]): The credit check, built from the configuration by default.
            journal (Optional[CallJournal]): The journal of the calls, the project's by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.kind = kind
        self.task = task
        self.brief = brief
        self.answer_model = answer
        self.config = config
        self.project = project
        self.folder = folder
        self.ticket = ticket
        self.command = command
        self.routing = routing
        self.requests = requests
        self.throttle = throttle
        self.credit = credit
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> OneShotAgent[AnswerT]:
        """Build a new one-off call.

        Returns:
            OneShotAgent[AnswerT]: A new call, not yet initialised.
        """
        self.logger.debug("Creating the call of the %s agent of %s.", self.kind.value, self.task)
        return OneShotAgent(
            self.kind,
            self.task,
            self.brief,
            self.answer_model,
            self.config,
            self.project,
            folder=self.folder,
            ticket=self.ticket,
            command=self.command,
            routing=self.routing,
            requests=self.requests,
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        )
