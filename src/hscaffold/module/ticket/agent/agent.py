from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, Optional, Type, TypeVar, cast

# Third-party imports
from pydantic import BaseModel, ValidationError

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.agent.request.request import TicketRequestBuilder
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid, SETicketToolMissing

AnswerT = TypeVar("AnswerT", bound=BaseModel)


class TicketAgent:
    """The call through which the ticket module asks one agent for a structured answer.

    Attributes:
        root (Path): The project root the agent works in.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first configured tool.
        lookup (AdapterLookup): The loader of the adapters.
        journal (Optional[CallJournal]): The journal given to every call, the call's default when ``None``.
        throttle (Optional[MachineThrottle]): The throttle given to every call, the call's default when ``None``.
        credit (Optional[CreditCheck]): The credit check given to every call, the call's default when ``None``.
        requests (TicketRequestBuilder): The builder of requests, which keeps every agent read-only.
        logger (Logger): The logger of the class.

    Notes:
        - **The prompt and the answer are never logged or quoted**, only the ticket, the kind and the error type.
        - The untrusted values of a brief are neutralised by ``BriefRenderer`` before they fill it.
        - ``OneShotAgent`` runs the agent, retries it and validates its answer.
    """

    def __init__(
        self,
        root: Path,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        journal: Optional[CallJournal] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent call.

        Args:
            root (Path): The project root the agent works in.
            adapter (Optional[AiToolAdapter]): The adapter to use, the first configured tool when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            journal (Optional[CallJournal]): The journal of the calls, the call's default when ``None``.
            throttle (Optional[MachineThrottle]): The throttle of the calls, the call's default when ``None``.
            credit (Optional[CreditCheck]): The credit check of the calls, the call's default when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
        self.journal = journal
        self.throttle = throttle
        self.credit = credit
        self.requests = TicketRequestBuilder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, error: SEAgentAnswerInvalid, kind: AgentKind, ticket_id: str) -> SETicketAgentAnswerInvalid:
        """Build the error of a refused answer from what refused it.

        Args:
            error (SEAgentAnswerInvalid): The error of the call, whose cause is the refusal of the answer model.
            kind (AgentKind): The kind of the agent.
            ticket_id (str): The ticket the agent works for.

        Returns:
            SETicketAgentAnswerInvalid: The error, ready to be raised.
        """
        refused = error.__cause__
        if isinstance(refused, ValidationError):
            first = refused.errors()[0]
            field = ".".join(str(part) for part in first["loc"]) or "answer"
            self.logger.debug("The answer of %s is refused in the field %s.", ticket_id, field)
            return SETicketAgentAnswerInvalid(
                f"The {kind.value} answer of {ticket_id} is refused in the field {field}: {first['msg']}.",
                "Run the command again.",
            )
        detail = refused if isinstance(refused, SEInvalidModelException) else error
        self.logger.debug("The answer of %s is refused by %s.", ticket_id, type(detail).__name__)
        return SETicketAgentAnswerInvalid(
            f"The {kind.value} answer of {ticket_id} is refused: {detail.cause}", detail.action
        )

    async def _call(
        self, config: HarnessConfig, kind: AgentKind, ticket_id: str, brief: str, answer: Type[AnswerT]
    ) -> AnswerT:
        """Execute one call of an agent of a kind.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            kind (AgentKind): The kind of the agent.
            ticket_id (str): The ticket the agent works for.
            brief (str): The instruction given to the agent.
            answer (Type[AnswerT]): The model of the structured answer.

        Returns:
            AnswerT: The validated answer of the call.
        """
        call = OneShotAgentFactory(
            kind,
            ticket_id,
            brief,
            answer,
            config,
            self.root,
            ticket=ticket_id,
            routing=self.routing_for(config, kind),
            requests=self.requests,
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the %s agent of %s.", kind.value, ticket_id)
        await call.execute()
        self.logger.info("The %s agent of %s is done.", kind.value, ticket_id)
        return cast(AnswerT, call.answer)

    ############################
    # Publicly Exposed Methods #
    ############################

    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter:
        """Find the adapter to run the agent with.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AiToolAdapter: The adapter given, else the one of the first tool of ``ai-tools``.

        Raises:
            SETicketToolMissing: When no adapter was given and the configuration lists no tool.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.error("The configuration lists no AI tool.")
            raise SETicketToolMissing(
                "The configuration lists no AI tool.",
                "Add an AI tool to ai-tools in harness.yaml.",
            )
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    def routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting:
        """Route an agent kind to its tool, run by the adapter given when there is one.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            kind (AgentKind): The kind of the agent.

        Returns:
            AgentRouting: The routing of the call.

        Raises:
            SERoutingToolMissingError: When an adapter is given, the kind is not routed and ``ai-tools`` is empty.
        """
        if self.adapter is None:
            self.logger.debug("Routing the %s agent with the adapters of the configuration.", kind.value)
            return AgentRouting(config, lookup=self.lookup)
        self.logger.debug("Routing the %s agent to the adapter given.", kind.value)
        return AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter})

    async def ask(
        self,
        config: HarnessConfig,
        kind: AgentKind,
        ticket_id: str,
        template: Path,
        values: Dict[str, str],
        answer: Type[AnswerT],
    ) -> AnswerT:
        """Fill a template and ask one agent of a kind for a structured answer.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            kind (AgentKind): The kind of the agent.
            ticket_id (str): The ticket the agent works for.
            template (Path): The prompt template, with ``{{name}}`` placeholders.
            values (Dict[str, str]): The value of each placeholder.
            answer (Type[AnswerT]): The model of the structured answer.

        Returns:
            AnswerT: The structured answer of the agent, validated.

        Raises:
            SETicketAgentAnswerInvalid: When the run is not done, it wrote a file, or its answer is refused.
            SETemplateVariableMissing: When a placeholder has no value.
            SETicketToolMissing: When there is no adapter to run with.
            SEAgentUnavailable: When the tool cannot run the agent.
            SEAgentTimeout: When the agent ran past its timeout.
            SEAgentOutputUnreadable: When the answer of the tool cannot be read.
            SEScratchError: When the throwaway area cannot be made.
        """
        brief = BriefRenderer().fill(template, values)
        answer_guard = AsyncCallGuard(
            SETicketAgentAnswerInvalid,
            cause=f"The {kind.value} agent of {ticket_id} gave no usable answer.",
            action="Run the command again, and check the AI tool.",
            mapped=(SEAgentNotDone, SEAgentWriteRefused, SEAgentAnswerInvalid),
        )
        tool_guard = AsyncCallGuard(
            SETicketToolMissing,
            cause="The configuration lists no AI tool.",
            action="Add an AI tool to ai-tools in harness.yaml.",
            mapped=(SERoutingToolMissingError,),
        )
        try:
            return await tool_guard(answer_guard(self._call))(config, kind, ticket_id, brief, answer)
        except SETicketAgentAnswerInvalid as error:
            failure = error.__cause__
            if not isinstance(failure, SEAgentAnswerInvalid):
                self.logger.error("The %s agent of %s gave no usable answer.", kind.value, ticket_id)
                raise
            refused = failure.__cause__
            self.logger.error("The %s answer of %s is refused: %s.", kind.value, ticket_id, type(refused).__name__)
            raise self._refusal(failure, kind, ticket_id) from refused
