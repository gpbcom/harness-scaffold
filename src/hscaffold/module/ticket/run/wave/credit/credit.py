from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalError
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.flow import TicketFlow


class WaveCredit:
    """The credit share of one agent of a ticket wave, from the one credit check of the machine.

    Attributes:
        SHARE (ClassVar[CreditShare]): What one agent takes: one request and no tokens.
        root (Path): The project root.
        recorder (JournalRecorder): The recorder of the run journal.
        adapter (AiToolAdapter): The adapter of the AI coding tool used when there is no routing.
        routing (Optional[AgentRouting]): The routing of the agent kinds to tools, ``None`` for one tool.
        credit (Optional[CreditCheck]): The given credit check, else the one built at first use.
        logger (Logger): The logger of the wave credit.

    Notes:
        - **A running agent is never stopped**: only an agent about to start waits.
        - It takes no throttle slot and reports no rate-limit answer.
    """

    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)

    def __init__(
        self,
        root: Path,
        recorder: JournalRecorder,
        adapter: AiToolAdapter,
        routing: Optional[AgentRouting] = None,
        credit: Optional[CreditCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the credit share of the agents of one wave.

        Args:
            root (Path): The project root.
            recorder (JournalRecorder): The recorder of the run journal.
            adapter (AiToolAdapter): The adapter used when there is no routing.
            routing (Optional[AgentRouting]): The routing of the agent kinds, ``None`` for one tool.
            credit (Optional[CreditCheck]): The credit check to use, built at first use when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.recorder = recorder
        self.adapter = adapter
        self.routing = routing
        self.credit = credit
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _record(self, task_id: str, wait: Optional[CreditWait]) -> None:
        """Write, or clear, the credit wait of a task in the run journal, never raising a journal error.

        Args:
            task_id (str): The id of the task.
            wait (Optional[CreditWait]): The wait, ``None`` to clear it.

        Notes:
            - A journal that cannot be written is reported at ``WARNING``, so that the wait goes on.
        """
        try:
            self.recorder.task_waiting(task_id, wait)
        except SEJournalError as error:
            self.logger.warning("The credit wait of %s cannot be recorded: %s.", task_id, type(error).__name__)
            return
        self.logger.debug("Wrote the credit wait of %s in the journal.", task_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    def provider_for(self, kind: AgentKind) -> str:
        """Find the provider whose budget an agent of a kind draws on.

        Args:
            kind (AgentKind): The kind of the agent.

        Returns:
            str: The provider of the routed tool, else the catalogue provider or the id of the adapter.
        """
        provider = self.adapter.CATALOG_PROVIDER or self.adapter.ID
        if self.routing:
            provider = self.routing.provider_for(kind)
        self.logger.debug("An agent of kind %s draws on %s.", kind.value, provider)
        return provider

    def credit_check(self) -> CreditCheck:
        """Give the credit check, building it from ``harness.yaml`` at first use.

        Returns:
            CreditCheck: The given check, else the one built once and kept.

        Raises:
            SETicketConfigRefused: When ``harness.yaml`` exists but cannot be used.
            SETicketModuleOff: When ``modules.tickets`` is false.

        Notes:
            - With no ``harness.yaml``, or no ``orchestrator.credit`` in it, the check has no budget.
        """
        if self.credit is not None:
            return self.credit
        policy = CreditPolicy()
        if (self.root / TicketFlow.CONFIG_FILE).exists():
            section = TicketFlow(self.root).harness().orchestrator
            if section and section.credit:
                policy = section.credit
        self.credit = CreditCheck(policy)
        self.logger.debug("Built the credit check with %d budgets.", len(policy.budgets))
        return self.credit

    def give_back(self, grant: CreditGrant) -> None:
        """Give a credit share back, never raising a harness error.

        Args:
            grant (CreditGrant): The grant of the agent.

        Notes:
            - A grant that cannot be given back is reported at ``WARNING``, so that it hides no outcome.
        """
        try:
            self.credit_check().give_back(grant)
        except SEError as error:
            self.logger.warning("The credit share of %s cannot be given back: %s.", grant.task, type(error).__name__)
            return
        self.logger.debug("Gave the credit share of %s back.", grant.task)

    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant:
        """Wait until the agent of a task is granted its credit share.

        Args:
            task_id (str): The id of the task.
            kind (AgentKind): The kind of the agent.
            record (bool): Whether the wait is written in the run journal.

        Returns:
            CreditGrant: The grant, to give back once the agent has ended.

        Raises:
            SECreditGrantInvalidProvider: When the provider is not a provider id.
            SETicketConfigRefused: When ``harness.yaml`` exists but cannot be used.
            SETicketModuleOff: When ``modules.tickets`` is false.

        Notes:
            - Each new wait is written once, and cleared when the share is granted or the wait is cancelled.
        """
        check = self.credit_check()
        provider = self.provider_for(kind)
        recorded: Optional[CreditWait] = None
        try:
            while True:
                outcome = check.try_take(provider, task_id, self.SHARE)
                match outcome:
                    case CreditGrant():
                        self.logger.info("%s has its credit share of %s.", task_id, provider)
                        return outcome
                    case CreditWait():
                        self.logger.debug("%s waits for credit: %s.", task_id, outcome.summary)
                        if record and outcome != recorded:
                            self._record(task_id, outcome)
                            recorded = outcome
                await asyncio.sleep(check.poll_interval_s)
        finally:
            if recorded is not None:
                self._record(task_id, None)
