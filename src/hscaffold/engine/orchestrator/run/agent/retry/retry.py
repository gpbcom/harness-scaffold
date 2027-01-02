from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.ending.ending import AgentEnding
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentOutputUnreadable
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.work.work import WorktreeWork
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult


class AgentRetry(AsyncRunnable):
    """One task's agent, run once more when it ends without its result (REQ-T06-11).

    Attributes:
        ATTEMPTS_MAX (ClassVar[int]): The most runs of one task, the first included.
        WORK_SOURCE (ClassVar[str]): The source named on the block of the worktree changes.
        NOTES_SOURCE (ClassVar[str]): The source named on the block of the earlier notes.
        RETRY_BRIEF (ClassVar[str]): The prompt of the second run.
        adapter (AiToolAdapter): The adapter of the tool.
        request (AgentRequest): The request of the first run.
        worktree (Optional[Worktree]): The worktree of the task, if it has one.
        recorder (Optional[JournalRecorder]): The journal of the run the throttle waits are written to, if any.
        work (WorktreeWork): The reader of what the worktree holds.
        block (UntrustedBlock): The mark that the work and the notes are data.
        ending (AgentEnding): The reader of the endings.
        attempts (int): The runs started, 0 until ``run()``.
        causes (List[AgentEndCause]): One cause for each ending without its result.
        result (Optional[AgentResult]): The final result, ``None`` until ``run()`` ends.
        current (Optional[AgentRun]): The run going, ``None`` when none is.
        logger (Logger): The logger of the class.

    Notes:
        - It starts no process itself: each attempt is a new ``AgentRun`` from ``AgentRunFactory``.
        - **Never more than ``ATTEMPTS_MAX`` runs, and an ending without result is never a done result.**
        - **The work and the notes of the first run are outside text, so each is in an untrusted block.**
        - No prompt, answer or note is logged, only the task id, the cause and the counts.
    """

    ATTEMPTS_MAX: ClassVar[int] = 2
    WORK_SOURCE: ClassVar[str] = "worktree changes"
    NOTES_SOURCE: ClassVar[str] = "earlier run notes"
    RETRY_BRIEF: ClassVar[str] = (
        "{prompt}\n\nYour earlier run of this task ended without its result ({cause}). "
        "Continue from your earlier work.\n{instruction}\nChanges in your worktree:\n{work}\nYour notes:\n{notes}"
    )

    def __init__(
        self,
        adapter: AiToolAdapter,
        request: AgentRequest,
        worktree: Optional[Worktree] = None,
        recorder: Optional[JournalRecorder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the retry, not started.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            request (AgentRequest): The request of the first run.
            worktree (Optional[Worktree]): The worktree of the task, if it has one.
            recorder (Optional[JournalRecorder]): The journal of the run, nothing is recorded when ``None``.
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        super().__init__()
        self.adapter = adapter
        self.request = request
        self.worktree = worktree
        self.recorder = recorder
        self.work = WorktreeWork()
        self.block = UntrustedBlock()
        self.ending = AgentEnding()
        self.attempts = 0
        self.causes: List[AgentEndCause] = []
        self.result: Optional[AgentResult] = None
        self.current: Optional[AgentRun] = None
        self.logger = logger if logger else getLogger(__name__)

    @property
    def retried(self) -> bool:
        """Tell whether a second run was started.

        Returns:
            bool: ``True`` when more than one run was started.
        """
        return self.attempts > 1

    @property
    def failed(self) -> bool:
        """Tell whether the last run ended without its result.

        Returns:
            bool: ``True`` when the last attempt ended without its result.
        """
        return len(self.causes) >= self.attempts > 0

    @property
    def cause(self) -> Optional[AgentEndCause]:
        """Give the last cause of an ending without result.

        Returns:
            Optional[AgentEndCause]: The last of ``causes``, ``None`` when there is none.
        """
        return self.causes[-1] if self.causes else None

    ############################
    # Internal Helpers Methods #
    ############################

    def _failure(self, started: datetime, cause: AgentEndCause, run: AgentRun) -> AgentResult:
        """Build the failed result of two endings without result.

        Args:
            started (datetime): When the first run started.
            cause (AgentEndCause): The cause of the last ending.
            run (AgentRun): The last run, whose lacks the result keeps.

        Returns:
            AgentResult: A result with the status ``FAILED``.
        """
        self.logger.debug("Building the failed result of %s.", self.request.task_id)
        text = f"The agent ended without its result twice: {cause.value}."
        return AgentResult(
            task_id=self.request.task_id,
            status=AgentStatus.FAILED,
            output=AgentOutput(text=text),
            started=started,
            ended=datetime.now(UTC),
            lacks=run.lacks,
        )

    async def _attempt(self) -> Tuple[AgentRun, Optional[SEAgentOutputUnreadable]]:
        """Run the agent once, with the request of the attempt.

        Returns:
            Tuple[AgentRun, Optional[SEAgentOutputUnreadable]]: The run and the error of an unreadable answer.

        Raises:
            SEAgentTimeout: When the agent ran past its timeout.
            SEAgentUnavailable: When the tool cannot run the agent.
        """
        self.logger.debug("Starting attempt %d of %s.", self.attempts + 1, self.request.task_id)
        run = AgentRunFactory(self.adapter, self.request, recorder=self.recorder).create()
        self.current = run
        self.attempts += 1
        try:
            await run.execute()
        except SEAgentOutputUnreadable as error:
            return run, error
        return run, None

    async def _brief(self, cause: AgentEndCause, run: AgentRun, error: Optional[SEAgentOutputUnreadable]) -> str:
        """Build the prompt of the second run.

        Args:
            cause (AgentEndCause): The cause of the first ending.
            run (AgentRun): The first run.
            error (Optional[SEAgentOutputUnreadable]): The error of the first run, if any.

        Returns:
            str: The first prompt, the cause, and the work done and the notes of the first run in untrusted blocks.
        """
        self.logger.debug("Building the retry brief of %s for %s.", self.request.task_id, cause.value)
        work = WorktreeWork.NONE
        if self.worktree is not None:
            work = await self.work.summary(self.worktree)
        notes = ""
        if run.result is not None:
            notes = run.result.output.text
        elif error is not None:
            notes = error.cause
        return self.RETRY_BRIEF.format(
            prompt=self.request.prompt,
            cause=cause.value,
            instruction=UntrustedBlock.INSTRUCTION,
            work=self.block.wrap(self.WORK_SOURCE, work),
            notes=self.block.wrap(self.NOTES_SOURCE, notes.strip() or WorktreeWork.NONE),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing: each run acquires its own tool."""
        self.logger.debug("Agent retry of %s is ready.", self.request.task_id)

    async def run(self) -> None:
        """Run the agent, and once more when it ends without its result, and keep the outcome in ``result``.

        Raises:
            SEAgentTimeout: When a run ran past its timeout.
            SEAgentUnavailable: When the tool cannot run the agent.
        """
        started = datetime.now(UTC)
        first_request = self.request
        run, error = await self._attempt()
        cause = self.ending.ending(run.result, error)
        if cause is None:
            self.result = run.result
            return
        self.causes.append(cause)
        self.logger.warning(
            "Agent of %s ended without its result (%s), so it runs once more.", first_request.task_id, cause.value
        )
        brief = await self._brief(cause, run, error)
        self.request = first_request.model_copy(update={"prompt": brief})
        run, error = await self._attempt()
        cause = self.ending.ending(run.result, error)
        if cause is None:
            self.result = run.result
            return
        self.causes.append(cause)
        self.result = self._failure(started, cause, run)
        self.logger.error(
            "Agent of %s ended without its result twice: %s, after %d runs.",
            first_request.task_id,
            cause.value,
            self.attempts,
        )

    async def close(self) -> None:
        """Close the run still going, safely when none started."""
        if self.current is not None:
            await self.current.close()
