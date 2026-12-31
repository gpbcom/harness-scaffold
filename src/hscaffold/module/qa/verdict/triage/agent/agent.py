from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.model import QaModel
from hscaffold.module.qa.verdict.exception import SEVerdictToolMissing, SEVerdictTriageInvalid


class TriageAgent:
    """Asks the triage agent, an agent that ran no test, about one candidate.

    Attributes:
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        TASK_ID (ClassVar[str]): The task id prefix of the calls.
        PROMPT (ClassVar[str]): The brief of the call.
        ACTION (ClassVar[str]): The action of a refused triage.
        folder (Path): The run folder that holds the evidence files.
        routing (Optional[AgentRouting]): The routing of the call, built from the configuration when ``None``.
        project (Optional[Path]): The project root, the run folder stands for it when ``None``.
        throttle (Optional[MachineThrottle]): The throttle of the call, built from the configuration when ``None``.
        credit (Optional[CreditCheck]): The credit check of the call, built from the configuration when ``None``.
        journal (Optional[CallJournal]): The journal of the call, the project's when ``None``.
        attempts (int): The number of runs made by the last call of ``ask``.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may only read and search (BR-F8-01), and only the evidence files of the run folder.
        - **Neither the prompt nor the answer is ever logged or quoted**, only the candidate id.
    """

    KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER
    TASK_ID: ClassVar[str] = "qa-triage"
    PROMPT: ClassVar[str] = (
        "Read only the evidence files of your working folder.\n"
        "Never read code, never run a test, never search the web.\n"
        "Triage this candidate finding.\n"
        "Candidate: {candidate}\n"
        "Source: {source}\n"
        "Persona: {persona}\n"
        "Scenario: {scenario}\n"
        "Specification IDs: {spec_refs}\n"
        "Evidence files: {evidence}\n"
        "Answer with one structured result and nothing else.\n"
        "Its kebab-case keys are: candidate, kind, impact, severity, spec-refs, quote.\n"
        "A bug must cite a specification ID in spec-refs and quote its line in at most 25 words."
    )
    ACTION: ClassVar[str] = "Run the command again, and check the AI tool."

    def __init__(
        self,
        folder: Path,
        routing: Optional[AgentRouting] = None,
        project: Optional[Path] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent call.

        Args:
            folder (Path): The run folder that holds the evidence files.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            project (Optional[Path]): The project root, the run folder stands for it when ``None``.
            throttle (Optional[MachineThrottle]): The throttle, built from the configuration when ``None``.
            credit (Optional[CreditCheck]): The credit check, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the calls, the project's when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.folder = folder
        self.routing = routing
        self.project = project
        self.throttle = throttle
        self.credit = credit
        self.journal = journal
        self.attempts = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _checked(
        self, answer: TriageAnswer, candidate: TriageCandidate, known_ids: Optional[Sequence[str]]
    ) -> TriageAnswer:
        """Check what the answer model alone cannot: the candidate answered and the IDs cited.

        Args:
            answer (TriageAnswer): The answer of the call.
            candidate (TriageCandidate): The candidate that was triaged.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            TriageAnswer: The checked answer.

        Raises:
            SEVerdictTriageInvalid: When the answer is for another candidate, or cites an unknown ID.
        """
        if answer.candidate != candidate.id:
            self.logger.error("The answer for %s is for another candidate.", candidate.id)
            raise SEVerdictTriageInvalid(
                f"The triage agent of {candidate.id} answered for another candidate.", self.ACTION
            )
        if known_ids is None:
            self.logger.debug("The answer for %s is valid, its IDs unchecked.", candidate.id)
            return answer
        try:
            checked = TriageAnswer.model_validate(
                answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}
            )
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The answer for %s is invalid: %s.", candidate.id, type(error).__name__)
            raise SEVerdictTriageInvalid(
                f"The triage agent of {candidate.id} gave an invalid answer.", self.ACTION
            ) from error
        self.logger.debug("The answer for %s is valid.", candidate.id)
        return checked

    ############################
    # Publicly Exposed Methods #
    ############################

    def prompt(self, candidate: TriageCandidate) -> str:
        """Fill the prompt with the candidate.

        Args:
            candidate (TriageCandidate): The candidate to triage.

        Returns:
            str: ``PROMPT``, filled.
        """
        self.logger.debug("Filling the prompt of %s.", candidate.id)
        return self.PROMPT.format(
            candidate=candidate.id,
            source=candidate.source.value,
            persona=candidate.persona,
            scenario=candidate.scenario if candidate.scenario else "none",
            spec_refs=", ".join(candidate.spec_refs) if candidate.spec_refs else "none",
            evidence=", ".join(candidate.evidence) if candidate.evidence else "none",
        )

    async def ask(
        self,
        config: HarnessConfig,
        candidate: TriageCandidate,
        known_ids: Optional[Sequence[str]] = None,
    ) -> TriageAnswer:
        """Ask the triage agent about one candidate, in one call.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            candidate (TriageCandidate): The candidate to triage.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            TriageAnswer: The validated answer.

        Raises:
            SEVerdictTriageInvalid: When the call gave no valid answer, or the answer fails a check.
            SEVerdictToolMissing: When there is no AI tool to run with.
            SEAgentUnavailable: When the tool cannot run the agent.
            SEAgentTimeout: When the agent ran past its timeout.
            SEAgentOutputUnreadable: When the answer of the tool cannot be read.
            SEAgentWriteRefused: When the agent wrote in its folder.
        """
        call = OneShotAgentFactory(
            self.KIND,
            f"{self.TASK_ID}-{candidate.id}",
            self.prompt(candidate),
            TriageAnswer,
            config,
            self.project if self.project else self.folder,
            folder=self.folder if self.project else None,
            routing=self.routing,
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        refused = f"The triage agent of {candidate.id} gave no valid answer."
        answered = AsyncCallGuard(
            SEVerdictTriageInvalid,
            cause=refused,
            action=self.ACTION,
            mapped=(SEAgentNotDone, SEAgentAnswerInvalid),
        )
        equipped = AsyncCallGuard(
            SEVerdictToolMissing,
            cause="The configuration lists no AI tool.",
            action="Add an AI tool to ai-tools in harness.yaml.",
            mapped=(SERoutingToolMissingError,),
        )
        try:
            await equipped(answered(call.execute))()
        finally:
            self.attempts = call.attempts
        if call.answer is None:
            self.logger.error("The call for %s ended with no answer.", candidate.id)
            raise SEVerdictTriageInvalid(refused, self.ACTION)
        answer = self._checked(call.answer, candidate, known_ids)
        self.logger.info("The triage agent of %s is done in %d runs.", candidate.id, self.attempts)
        return answer
