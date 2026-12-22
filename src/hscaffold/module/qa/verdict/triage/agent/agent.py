from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Sequence

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.model import QaModel
from hscaffold.module.qa.verdict.exception import SEVerdictToolMissing, SEVerdictTriageInvalid


class TriageAgent:
    """Starts the triage agent, an agent that ran no test, on one candidate.

    Attributes:
        TASK_ID (ClassVar[str]): The task id prefix of the runs.
        TIER (ClassVar[AgentTier]): The capability tier of the agent.
        TIMEOUT_S (ClassVar[int]): The time one run may take, in seconds.
        ATTEMPTS_MAX (ClassVar[int]): The number of runs before the answer is refused.
        PROMPT (ClassVar[str]): The prompt of the first run.
        RETRY (ClassVar[str]): The prompt of the second run, with an ``{error}`` placeholder.
        folder (Path): The run folder that holds the evidence files.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first configured tool.
        lookup (AdapterLookup): The loader of the adapters.
        attempts (int): The number of runs made by the last call of ``ask``.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may only read and search (BR-F8-01), and only the evidence files of the run folder.
        - **Neither the prompt nor the answer is ever logged or quoted**, only the candidate id and the status.
    """

    TASK_ID: ClassVar[str] = "qa-triage"
    TIER: ClassVar[AgentTier] = AgentTier.MID
    TIMEOUT_S: ClassVar[int] = 1800
    ATTEMPTS_MAX: ClassVar[int] = 2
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
    RETRY: ClassVar[str] = PROMPT + "\n\nYour previous answer was refused: {error}\nAnswer again.\n"

    def __init__(
        self,
        folder: Path,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent call.

        Args:
            folder (Path): The run folder that holds the evidence files.
            adapter (Optional[AiToolAdapter]): The adapter to use, the first configured tool when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.folder = folder
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
        self.attempts = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, error: SEVerdictTriageInvalid) -> str:
        """Name the refusal without quoting the answer.

        Args:
            error (SEVerdictTriageInvalid): The refusal.

        Returns:
            str: The class name of the cause of the refusal, else of the refusal itself.
        """
        cause = error.__cause__
        name = type(cause).__name__ if cause is not None else type(error).__name__
        self.logger.debug("Naming the refusal %s.", name)
        return name

    ############################
    # Publicly Exposed Methods #
    ############################

    def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str:
        """Fill the prompt with the candidate.

        Args:
            candidate (TriageCandidate): The candidate to triage.
            error (Optional[str]): The name of the refusal of the previous answer, ``None`` on the first run.

        Returns:
            str: ``PROMPT``, or ``RETRY`` when an error is given.
        """
        values = {
            "candidate": candidate.id,
            "source": candidate.source.value,
            "persona": candidate.persona,
            "scenario": candidate.scenario if candidate.scenario else "none",
            "spec_refs": ", ".join(candidate.spec_refs) if candidate.spec_refs else "none",
            "evidence": ", ".join(candidate.evidence) if candidate.evidence else "none",
        }
        self.logger.debug("Filling the prompt of %s.", candidate.id)
        if error is None:
            return self.PROMPT.format(**values)
        return self.RETRY.format(error=error, **values)

    def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest:
        """Build the read-only request of one run, on the run folder.

        Args:
            candidate (TriageCandidate): The candidate to triage.
            prompt (str): The prompt.

        Returns:
            AgentRequest: The request, with the read and search tools only.
        """
        return AgentRequest(
            task_id=f"{self.TASK_ID}-{candidate.id}",
            tier=self.TIER,
            prompt=prompt,
            tools=[AgentTool.READ, AgentTool.SEARCH],
            worktree=str(self.folder),
            timeout_s=self.TIMEOUT_S,
        )

    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter:
        """Find the adapter to run the agent with.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AiToolAdapter: The adapter given, else the one of the first tool of ``ai-tools``.

        Raises:
            SEVerdictToolMissing: When no adapter was given and the configuration lists no tool.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.error("The configuration lists no AI tool.")
            raise SEVerdictToolMissing(
                "The configuration lists no AI tool.",
                "Add an AI tool to ai-tools in harness.yaml.",
            )
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    def answer(
        self,
        result: Dict[str, JsonValue],
        candidate: TriageCandidate,
        known_ids: Optional[Sequence[str]] = None,
    ) -> TriageAnswer:
        """Validate the structured result of the agent.

        Args:
            result (Dict[str, JsonValue]): The structured result, with its ``status`` key.
            candidate (TriageCandidate): The candidate that was triaged.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            TriageAnswer: The validated answer.

        Raises:
            SEVerdictTriageInvalid: When the answer is refused, or answers another candidate.
        """
        data = {key: value for key, value in result.items() if key != AgentRun.STATUS_KEY}
        context = {QaModel.KNOWN_IDS: list(known_ids)} if known_ids is not None else None
        try:
            answer = TriageAnswer.model_validate(data, context=context)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The answer for %s is invalid: %s.", candidate.id, type(error).__name__)
            raise SEVerdictTriageInvalid(
                f"The triage agent of {candidate.id} gave an invalid answer.",
                "Run the command again, and check the AI tool.",
            ) from error
        if answer.candidate != candidate.id:
            self.logger.error("The answer for %s is for another candidate.", candidate.id)
            raise SEVerdictTriageInvalid(
                f"The triage agent of {candidate.id} answered for another candidate.",
                "Run the command again, and check the AI tool.",
            )
        self.logger.debug("The answer for %s is valid.", candidate.id)
        return answer

    async def ask(
        self,
        config: HarnessConfig,
        candidate: TriageCandidate,
        known_ids: Optional[Sequence[str]] = None,
    ) -> TriageAnswer:
        """Run the triage agent on one candidate, and retry once on a refused answer.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            candidate (TriageCandidate): The candidate to triage.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            TriageAnswer: The validated answer.

        Raises:
            SEVerdictTriageInvalid: When both runs gave no valid answer.
            SEVerdictToolMissing: When there is no adapter to run with.
        """
        adapter = self.adapter_for(config)
        prompt = self.prompt(candidate)
        self.attempts = 0
        refusal = "none"
        for _ in range(self.ATTEMPTS_MAX):
            self.attempts += 1
            run = AgentRunFactory(adapter, self.request(candidate, prompt)).create()
            self.logger.debug("Asking the triage agent of %s.", candidate.id)
            await run.execute()
            result = run.result
            if result is None or result.status != AgentStatus.DONE or result.output.result is None:
                status = result.status.value if result is not None else "none"
                self.logger.warning("The triage agent of %s gave no usable answer, status %s.", candidate.id, status)
                refusal = "no-usable-answer"
                prompt = self.prompt(candidate, refusal)
                continue
            try:
                answer = self.answer(result.output.result, candidate, known_ids)
            except SEVerdictTriageInvalid as error:
                refusal = self._refusal(error)
                self.logger.warning("Attempt %d for %s was refused: %s.", self.attempts, candidate.id, refusal)
                prompt = self.prompt(candidate, refusal)
                continue
            self.logger.info("The triage agent of %s is done in %d runs.", candidate.id, self.attempts)
            return answer
        self.logger.error("The triage agent of %s gave no valid answer, last refusal %s.", candidate.id, refusal)
        raise SEVerdictTriageInvalid(
            f"The triage agent of {candidate.id} gave no valid answer.",
            "Run the command again, and check the AI tool.",
        )
