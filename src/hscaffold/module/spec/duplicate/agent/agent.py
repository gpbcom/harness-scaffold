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
from hscaffold.model.module.spec.duplicate.enums import DuplicateStatus
from hscaffold.model.module.spec.duplicate.judgement.judgement import DuplicateJudgement
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.duplicate.exception import SEDuplicateAgentFailed


class DuplicateAgent:
    """The agent that asks the AI coding tool whether two pages describe the same persona or entity.

    Attributes:
        TASK_ID (ClassVar[str]): The template of the task id of a call.
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        PROMPT (ClassVar[str]): The template of the brief, with the placeholders ``kind``, ``first`` and ``second``.
        ACTION (ClassVar[str]): The action of a failed call.
        config (HarnessConfig): The validated ``harness.yaml``.
        project (Path): The project of the call.
        routing (Optional[AgentRouting]): The routing of the call, built from the configuration when ``None``.
        journal (Optional[CallJournal]): The journal of the call, the call's own when ``None``.
        logger (Logger): The logger of the class.

    Notes:
        - A spec-judge has no tool and works in an empty throwaway folder.
        - It sees the two pages only, never picks an option and never edits a page (D58).
        - **Neither the brief, the page texts nor the answer is ever logged.**
    """

    TASK_ID: ClassVar[str] = "duplicate-{number}"
    KIND: ClassVar[AgentKind] = AgentKind.SPEC_JUDGE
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
    ACTION: ClassVar[str] = "Check the AI coding tool, then run the check again."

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
            project (Path): The project of the call.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the calls, the call's own when ``None``.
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

    async def _judgement(self, brief: str, number: int) -> DuplicateJudgement:
        """Make the one call of a pair.

        Args:
            brief (str): The brief of the call.
            number (int): The number of the pair, for the task id.

        Returns:
            DuplicateJudgement: The validated answer.

        Raises:
            SEDuplicateAgentFailed: If the call ends with no answer.
            SEAgentRunError: If the run fails or its answer is outside the brief.
            SEAgentKindError: If the kind of agent cannot be read.
            SERoutingError: If there is no tool to run with.
            SEScratchError: If the throwaway folder fails or is written in.
        """
        call = OneShotAgentFactory(
            self.KIND,
            self.TASK_ID.format(number=number),
            brief,
            DuplicateJudgement,
            self.config,
            self.project,
            folder=None,
            routing=self.routing,
            journal=self.journal,
        ).create()
        await call.execute()
        if call.answer is None:
            self.logger.error("The call of pair %d ended with no answer.", number)
            raise SEDuplicateAgentFailed("The call ended with no answer.", self.ACTION)
        self.logger.debug("The call of pair %d gave an answer.", number)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def brief(self, pair: DuplicatePair, first_text: str, second_text: str, number: int) -> str:
        """Fill the brief of one pair.

        Args:
            pair (DuplicatePair): The pair, of which only the kind is used.
            first_text (str): The text of the first page.
            second_text (str): The text of the second page.
            number (int): The number of the pair.

        Returns:
            str: ``PROMPT``, filled.
        """
        self.logger.debug("Filling the brief of pair %d.", number)
        return self.PROMPT.format(kind=pair.kind.value, first=first_text, second=second_text)

    async def review(self, pair: DuplicatePair, first_text: str, second_text: str, number: int) -> DuplicatePair:
        """Ask a spec-judge whether the two pages of a pair describe the same thing.

        Args:
            pair (DuplicatePair): The pair to review.
            first_text (str): The text of the first page.
            second_text (str): The text of the second page.
            number (int): The number of the pair, for the task id.

        Returns:
            DuplicatePair: A new pair, confirmed or cleared.

        Raises:
            SEDuplicateAgentFailed: If the call fails or its answer is outside the brief.
        """
        guard = AsyncCallGuard(
            SEDuplicateAgentFailed,
            action=self.ACTION,
            mapped=(SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError),
        )
        judgement = await guard(self._judgement)(self.brief(pair, first_text, second_text, number), number)
        status = DuplicateStatus.CONFIRMED if judgement.same else DuplicateStatus.CLEARED
        self.logger.info("The agent set pair %d to %s.", number, status.value)
        return pair.with_status(status)
