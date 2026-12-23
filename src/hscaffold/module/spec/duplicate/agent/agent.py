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
from hscaffold.model.module.spec.duplicate.enums import DuplicateStatus
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.duplicate.exception import SEDuplicateAgentFailed


class DuplicateAgent:
    """The agent that asks the AI coding tool whether two pages describe the same persona or entity.

    Attributes:
        TASK_ID (ClassVar[str]): The template of the task id of a run.
        TIER (ClassVar[AgentTier]): The tier of the agent.
        TIMEOUT_S (ClassVar[int]): The time the agent may take, in seconds.
        ANSWER_KEY (ClassVar[str]): The key of the structured result that holds the answer.
        PROMPT (ClassVar[str]): The template of the prompt, with the placeholders ``kind``, ``first`` and ``second``.
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        worktree (Path): The folder the agent works in.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may not read, edit, write or run anything: its request holds no tool.
        - It sees the two pages only, never picks an option and never edits a page (D58).
        - **Neither the prompt, the page texts nor the output is ever logged.**
    """

    TASK_ID: ClassVar[str] = "duplicate-{number}"
    TIER: ClassVar[AgentTier] = AgentTier.LIGHT
    TIMEOUT_S: ClassVar[int] = 300
    ANSWER_KEY: ClassVar[str] = "same"
    PROMPT: ClassVar[str] = (
        "Two pages come from the specifications of one project.\n"
        "Say whether they describe the same {kind}.\n"
        "Answer with one JSON object and nothing else, shaped as "
        '{{"same": bool, "reason": str}}.\n'
        "Never choose what to do with the pages: only say whether they describe the same thing.\n\n"
        "First page:\n{first}\n\n"
        "Second page:\n{second}\n"
        "End of the two pages."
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

    def _failed(self, cause: str) -> SEDuplicateAgentFailed:
        """Build the exception of a failure.

        Args:
            cause (str): The sentence that says what went wrong, with no page text.

        Returns:
            SEDuplicateAgentFailed: The exception to raise.
        """
        self.logger.debug("The confirming agent failed.")
        return SEDuplicateAgentFailed(cause, "Check the AI coding tool, then run the check again.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def request(self, pair: DuplicatePair, first_text: str, second_text: str, number: int) -> AgentRequest:
        """Build the request of the agent of one pair.

        Args:
            pair (DuplicatePair): The pair, of which only the kind is used.
            first_text (str): The text of the first page.
            second_text (str): The text of the second page.
            number (int): The number of the pair, for the task id.

        Returns:
            AgentRequest: The request, with no tool.
        """
        self.logger.debug("Building the request of pair %d.", number)
        return AgentRequest(
            task_id=self.TASK_ID.format(number=number),
            tier=self.TIER,
            prompt=self.PROMPT.format(kind=pair.kind.value, first=first_text, second=second_text),
            tools=[],
            worktree=str(self.worktree),
            timeout_s=self.TIMEOUT_S,
        )

    async def review(self, pair: DuplicatePair, first_text: str, second_text: str, number: int) -> DuplicatePair:
        """Ask the agent whether the two pages of a pair describe the same thing.

        Args:
            pair (DuplicatePair): The pair to review.
            first_text (str): The text of the first page.
            second_text (str): The text of the second page.
            number (int): The number of the pair, for the task id.

        Returns:
            DuplicatePair: A new pair, confirmed or cleared.

        Raises:
            SEDuplicateAgentFailed: If the run fails or its answer is outside the brief.
        """
        run = AgentRunFactory(self.adapter, self.request(pair, first_text, second_text, number)).create()
        try:
            await run.execute()
        except SEAgentRunError as error:
            self.logger.error("The run of pair %d failed: %s.", number, type(error).__name__)
            raise self._failed(f"The run failed with {type(error).__name__}.") from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            self.logger.error("The run of pair %d did not end done.", number)
            raise self._failed("The run did not end done.")
        answer = result.output.result.get(self.ANSWER_KEY) if result.output.result is not None else None
        if not isinstance(answer, bool):
            self.logger.error("The agent of pair %d gave no yes or no answer.", number)
            raise self._failed("The agent gave no yes or no answer.")
        status = DuplicateStatus.CONFIRMED if answer else DuplicateStatus.CLEARED
        self.logger.info("The agent set pair %d to %s.", number, status.value)
        return pair.with_status(status)
