from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.qa.persona.answer.answer import PersonaAnswer
from hscaffold.model.module.qa.persona.draw.draw import PersonaDraw
from hscaffold.module.qa.persona.exception import SEPersonaOutputInvalid
from hscaffold.module.qa.persona.roster.roster import PersonaRoster


class PersonaAgent:
    """The persona writer that draws the personas from the exported specifications, asked through the one-off call.

    Attributes:
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        TASK_ID (ClassVar[str]): The task id of the call.
        INVALID_REPORT (ClassVar[str]): The report of an answer that is still invalid after the retry.
        ACTION (ClassVar[str]): The action of the error of an answer that cannot be used.
        PROMPT (ClassVar[str]): The brief of the agent.
        roster (PersonaRoster): The roster that validates the records of an answer.
        routing (Optional[AgentRouting]): The routing of the call, ``None`` to build it from the configuration.
        throttle (Optional[MachineThrottle]): The throttle of the call, ``None`` to build it from the configuration.
        credit (Optional[CreditCheck]): The credit check of the call, ``None`` to build it from the configuration.
        journal (Optional[CallJournal]): The journal of the call, ``None`` for the project's.
        attempts (int): The number of runs made by the last call of ``draw``.
        logger (Logger): The logger of the class.

    Notes:
        - The kind of agent may only read and search (BR-F8-01), and its tool refuses the rest.
        - **Neither the prompt nor the answer is ever logged or quoted.**
    """

    KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER
    TASK_ID: ClassVar[str] = "qa-personas"
    INVALID_REPORT: ClassVar[str] = "agent-output-invalid"
    ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
    PROMPT: ClassVar[str] = (
        "Read only the specification files of the working folder.\n"
        "Never read code, never invent a role the specifications do not state, never search the web.\n"
        "Draw the personas of the people who use the product, and list the indirect personas "
        "with kind: indirect.\n"
        "Answer with one structured result and nothing else.\n"
        'Its key "personas" is a list of records with kebab-case keys: id, spec-name, spec-refs, kind, '
        "surfaces, skill, language, device, vocabulary, never-does, habits, priority, status.\n"
        'Its key "denied" is the list of the paths of every read that was refused.'
    )

    def __init__(
        self,
        roster: PersonaRoster,
        routing: Optional[AgentRouting] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            roster (PersonaRoster): The roster that validates the records.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            throttle (Optional[MachineThrottle]): The throttle, built from the configuration when ``None``.
            credit (Optional[CreditCheck]): The credit check, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the call, the project's when ``None``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.roster = roster
        self.routing = routing
        self.throttle = throttle
        self.credit = credit
        self.journal = journal
        self.attempts = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _report(self) -> str:
        """Say that no valid answer came after the attempts of the call's retry policy.

        Returns:
            str: The cause of the error of an answer that cannot be used.
        """
        attempts = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts
        self.logger.debug("A call of the persona writer makes %d attempts.", attempts)
        return f"{self.INVALID_REPORT}: no valid answer after {attempts} attempts."

    async def _answer(self, config: HarnessConfig, folder: Path) -> PersonaAnswer:
        """Make the one-off call, and keep the number of its runs.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (Path): The folder holding the exported specifications, the project of the call.

        Returns:
            PersonaAnswer: The validated answer.

        Raises:
            SEPersonaOutputInvalid: When the call ends with no answer.
        """
        self.attempts = 0
        call = OneShotAgentFactory(
            self.KIND,
            self.TASK_ID,
            self.PROMPT,
            PersonaAnswer,
            config,
            folder,
            routing=self.routing,
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the persona writer.")
        try:
            await call.execute()
        finally:
            self.attempts = call.attempts
        if call.answer is None:
            self.logger.error("The persona writer gave no usable answer.")
            raise SEPersonaOutputInvalid(self._report(), self.ACTION)
        self.logger.info("The persona writer answered after %d runs.", self.attempts)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:
        """Draw the personas of the exported specifications.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (Path): The folder holding the exported specifications.

        Returns:
            PersonaDraw: The valid personas, the refusals and the denied reads.

        Raises:
            SEPersonaOutputInvalid: When every attempt gave an unusable answer.
            SEAgentUnavailable: When the tool cannot run the agent.
            SEAgentTimeout: When the agent ran past its timeout.
            SEAgentOutputUnreadable: When the answer of the tool cannot be read.
            SEAgentWriteRefused: When the agent changed its throwaway area.
            SERoutingToolMissingError: When the kind has no tool, or its tool has no adapter.
        """
        guard = AsyncCallGuard(
            SEPersonaOutputInvalid,
            cause=self._report(),
            action=self.ACTION,
            mapped=(SEAgentNotDone, SEAgentAnswerInvalid),
        )
        answer = await guard(self._answer)(config, folder)
        for path in answer.denied:
            self.logger.warning("Denied a read outside the specifications: %s.", path)
        valid, refusals = self.roster.validate(answer.personas)
        self.logger.info("The persona writer drew %d records.", len(answer.personas))
        return PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied)
