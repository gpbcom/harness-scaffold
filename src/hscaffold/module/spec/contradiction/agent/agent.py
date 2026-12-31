from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindError, SEAgentRunError
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.judgement.judgement import ContradictionJudgement
from hscaffold.module.spec.contradiction.exception import SEContradictionAgentFailed


class ContradictionAgent:
    """The agent that asks the AI coding tool whether two statements contradict.

    Attributes:
        TASK_ID (ClassVar[str]): The template of the task id of a call.
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        PROMPT (ClassVar[str]): The template of the brief, with the placeholders ``first`` and ``second``.
        ACTION (ClassVar[str]): The action of a failed call.
        config (HarnessConfig): The validated ``harness.yaml``.
        project (Path): The project the call is made for.
        routing (Optional[AgentRouting]): The routing of the call, built from the configuration when ``None``.
        journal (Optional[CallJournal]): The journal of the call, the project's when ``None``.
        logger (Logger): The logger of the class.

    Notes:
        - The agent holds no tool and works in an empty throwaway folder the call makes.
        - It sees the two statements only, and never decides which one holds (BR-F4-08).
        - **Neither the brief, the statements nor the answer is ever logged.**
    """

    TASK_ID: ClassVar[str] = "contradiction-{number}"
    KIND: ClassVar[AgentKind] = AgentKind.SPEC_JUDGE
    PROMPT: ClassVar[str] = (
        "Two statements come from the specifications of one project.\n"
        "Say whether they contradict each other.\n"
        "Answer with one JSON object and nothing else, shaped as "
        '{{"contradiction": bool, "reason": str}}.\n'
        "Never decide which statement holds: only say whether they contradict.\n\n"
        "First statement:\n{first}\n\n"
        "Second statement:\n{second}\n"
    )
    ACTION: ClassVar[str] = "Check the AI coding tool, then search again."

    def __init__(
        self,
        config: HarnessConfig,
        project: Path,
        routing: Optional[AgentRouting] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            project (Path): The project the call is made for.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the calls, the project's when ``None``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.config = config
        self.project = project
        self.routing = routing
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _judge(self, candidate: ContradictionCandidate, number: int) -> ContradictionJudgement:
        """Make the one-off call of one candidate and read its answer.

        Args:
            candidate (ContradictionCandidate): The candidate to judge.
            number (int): The number of the candidate, for the task id.

        Returns:
            ContradictionJudgement: The validated answer.

        Raises:
            SEContradictionAgentFailed: If the call ends with no answer.
            SEAgentRunError: If the run fails or its answer is refused.
            SEAgentKindError: If the agent kind cannot be read.
            SERoutingError: If no AI tool can run the agent.
            SEScratchError: If the throwaway folder fails, or the agent wrote in it.
        """
        call = OneShotAgentFactory(
            self.KIND,
            self.TASK_ID.format(number=number),
            self.brief(candidate, number),
            ContradictionJudgement,
            self.config,
            self.project,
            folder=None,
            routing=self.routing,
            journal=self.journal,
        ).create()
        await call.execute()
        if call.answer is None:
            self.logger.error("The call of candidate %d ended with no answer.", number)
            raise SEContradictionAgentFailed("The agent gave no answer.", self.ACTION)
        self.logger.debug("The agent answered for candidate %d.", number)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def brief(self, candidate: ContradictionCandidate, number: int) -> str:
        """Fill the brief of the agent of one candidate.

        Args:
            candidate (ContradictionCandidate): The candidate, of which only the two texts are used.
            number (int): The number of the candidate.

        Returns:
            str: ``PROMPT``, filled.
        """
        self.logger.debug("Filling the brief of candidate %d.", number)
        return self.PROMPT.format(first=candidate.first.text, second=candidate.second.text)

    async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate:
        """Ask a spec-judge whether the two statements of a candidate contradict.

        Args:
            candidate (ContradictionCandidate): The candidate to review.
            number (int): The number of the candidate, for the task id.

        Returns:
            ContradictionCandidate: A new candidate, confirmed or cleared.

        Raises:
            SEContradictionAgentFailed: If the call fails, the agent writes a file or its answer is refused.
        """
        guard = AsyncCallGuard(
            SEContradictionAgentFailed,
            action=self.ACTION,
            mapped=(SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError),
        )
        judgement = await guard(self._judge)(candidate, number)
        status = ContradictionStatus.CONFIRMED if judgement.contradiction else ContradictionStatus.CLEARED
        self.logger.info("The agent set candidate %d to %s.", number, status.value)
        return candidate.with_status(status)
