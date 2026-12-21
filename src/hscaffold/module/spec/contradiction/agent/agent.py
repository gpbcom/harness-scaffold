from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.module.spec.contradiction.exception import SEContradictionAgentFailed


class ContradictionAgent:
    """The agent that asks the AI coding tool whether two statements contradict.

    Attributes:
        TASK_ID (ClassVar[str]): The template of the task id of a run.
        TIER (ClassVar[AgentTier]): The tier of the agent.
        TIMEOUT_S (ClassVar[int]): The time the agent may take, in seconds.
        ANSWER_KEY (ClassVar[str]): The key of the structured result that holds the answer.
        PROMPT (ClassVar[str]): The template of the prompt, with the placeholders ``first`` and ``second``.
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        worktree (Path): The folder the agent works in.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may not read, edit, write or run anything: its request holds no tool.
        - It sees the two statements only, and never decides which one holds (BR-F4-08).
        - **Neither the prompt, the statements nor the output is ever logged.**
    """

    TASK_ID: ClassVar[str] = "contradiction-{number}"
    TIER: ClassVar[AgentTier] = AgentTier.LIGHT
    TIMEOUT_S: ClassVar[int] = 300
    ANSWER_KEY: ClassVar[str] = "contradiction"
    PROMPT: ClassVar[str] = (
        "Two statements come from the specifications of one project.\n"
        "Say whether they contradict each other.\n"
        "Answer with one JSON object and nothing else, shaped as "
        '{{"contradiction": bool, "reason": str}}.\n'
        "Never decide which statement holds: only say whether they contradict.\n\n"
        "First statement:\n{first}\n\n"
        "Second statement:\n{second}\n"
    )

    def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None:
        """Create the agent.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            worktree (Path): The folder the agent works in.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.adapter = adapter
        self.worktree = worktree
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _failed(self, cause: str) -> SEContradictionAgentFailed:
        """Build the exception of a failure.

        Args:
            cause (str): The sentence that says what went wrong, with no statement text.

        Returns:
            SEContradictionAgentFailed: The exception to raise.
        """
        self.logger.debug("The confirming agent failed.")
        return SEContradictionAgentFailed(cause, "Check the AI coding tool, then search again.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest:
        """Build the request of the agent of one candidate.

        Args:
            candidate (ContradictionCandidate): The candidate, of which only the two texts are used.
            number (int): The number of the candidate, for the task id.

        Returns:
            AgentRequest: The request, with no tool.
        """
        self.logger.debug("Building the request of candidate %d.", number)
        return AgentRequest(
            task_id=self.TASK_ID.format(number=number),
            tier=self.TIER,
            prompt=self.PROMPT.format(first=candidate.first.text, second=candidate.second.text),
            tools=[],
            worktree=str(self.worktree),
            timeout_s=self.TIMEOUT_S,
        )

    async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate:
        """Ask the agent whether the two statements of a candidate contradict.

        Args:
            candidate (ContradictionCandidate): The candidate to review.
            number (int): The number of the candidate, for the task id.

        Returns:
            ContradictionCandidate: A new candidate, confirmed or cleared.

        Raises:
            SEContradictionAgentFailed: If the run fails or its answer is outside the brief.
        """
        run = AgentRunFactory(self.adapter, self.request(candidate, number)).create()
        try:
            await run.execute()
        except SEAgentRunError as error:
            self.logger.error("The run of candidate %d failed: %s.", number, type(error).__name__)
            raise self._failed(f"The run failed with {type(error).__name__}.") from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            self.logger.error("The run of candidate %d did not end done.", number)
            raise self._failed("The run did not end done.")
        answer = result.output.result.get(self.ANSWER_KEY) if result.output.result is not None else None
        if not isinstance(answer, bool):
            self.logger.error("The agent of candidate %d gave no yes or no answer.", number)
            raise self._failed("The agent gave no yes or no answer.")
        status = ContradictionStatus.CONFIRMED if answer else ContradictionStatus.CLEARED
        self.logger.info("The agent set candidate %d to %s.", number, status.value)
        return candidate.with_status(status)
