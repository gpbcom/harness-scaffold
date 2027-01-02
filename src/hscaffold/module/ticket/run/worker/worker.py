from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.brief.report.report import UntrustedReport
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.agent.retry.factory.factory import AgentRetryFactory
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffCommittedError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.handoff.exception import SEInvalidHandoffException
from hscaffold.model.engine.orchestrator.worktree.handoff.handoff import Handoff
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.prompt.prompt import WorkerPrompt
from hscaffold.module.ticket.run.sandbox.exception import SESandboxError
from hscaffold.module.ticket.run.sandbox.sandbox import SandboxPolicyReader
from hscaffold.module.ticket.timing.step.step import TicketSteps
from hscaffold.module.ticket.timing.timing import TicketTimings


class TaskWorker(AsyncRunnable):
    """One worker: one task, run by one agent in a worktree of its own (BR-F5-04).

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time the agent may take, in seconds.
        TESTS_AGENT (ClassVar[str]): The agent kind whose files must load once the task is done.
        BLOCKED_KEY (ClassVar[str]): The key of the answer that lists what blocks the task.
        ASSUMPTIONS_KEY (ClassVar[str]): The key of the answer that lists the assumptions.
        PROBLEM_KEY (ClassVar[str]): The key of the answer that says why the task failed.
        RETRY_PROBLEM (ClassVar[str]): The problem of an agent that ended without its result twice.
        root (Path): The main checkout.
        ticket_id (str): The identifier of the ticket.
        task (PlanTask): The task to run.
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        load (TicketTestLoad): What checks that the tests of a test-writer load.
        instruction (str): The instruction added to the prompt.
        sandbox (SandboxPolicyReader): What puts the sandbox policy on the request of the agent.
        worktree (Optional[Worktree]): The worktree, ``None`` until ``initialize()`` creates it.
        handoff (Optional[Handoff]): The saved hand-off, of status done or blocked, ``None`` otherwise.
        call (Optional[AgentCall]): The agent call of the task, ``None`` until the agent has run.
        request (Optional[AgentRequest]): The request the agent ran with, ``None`` until the run is prepared.
        problem (str): Why there is no hand-off, empty when there is one.
        cause (Optional[AgentEndCause]): The cause named when the agent ended without its result, ``None`` otherwise.
        final (bool): ``True`` when the agent was retried once and still ended without its result.
        logger (Logger): The logger of the worker.

    Notes:
        - The hand-off is saved before the tests are loaded, because the loading leaves caches in the worktree.
        - **No prompt, answer or problem text is logged**, only ids, statuses and counts.
        - A run that reports untrusted texts adds one event to ``PROGRESS.md``, whatever its status, with their
          count only: **no entry is logged, written, run or used as a path**.
        - An ``SEGitError`` is raised, every other failure of the task becomes ``problem``.
    """

    TIMEOUT_S: ClassVar[int] = 3600
    TESTS_AGENT: ClassVar[str] = "test-writer"
    BLOCKED_KEY: ClassVar[str] = "blocked-by"
    ASSUMPTIONS_KEY: ClassVar[str] = "assumptions"
    PROBLEM_KEY: ClassVar[str] = "problem"
    RETRY_PROBLEM: ClassVar[str] = "The agent of task {task} ended without its result twice ({cause})."

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        task: PlanTask,
        adapter: AiToolAdapter,
        load: TicketTestLoad,
        instruction: str = "",
        sandbox: Optional[SandboxPolicyReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the worker, not started yet.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The identifier of the ticket.
            task (PlanTask): The task to run.
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            load (TicketTestLoad): What checks that the tests of a test-writer load.
            instruction (str): The instruction added to the prompt.
            sandbox (Optional[SandboxPolicyReader]): The reader of the sandbox policy, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.task = task
        self.adapter = adapter
        self.load = load
        self.instruction = instruction
        self.sandbox = sandbox if sandbox else SandboxPolicyReader(root)
        self.worktree: Optional[Worktree] = None
        self.handoff: Optional[Handoff] = None
        self.call: Optional[AgentCall] = None
        self.request: Optional[AgentRequest] = None
        self.problem = ""
        self.cause: Optional[AgentEndCause] = None
        self.final = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _strings(self, key: str, answer: Optional[Dict[str, JsonValue]]) -> List[str]:
        """Read the non-empty strings of a list of the answer.

        Args:
            key (str): The key of the list.
            answer (Optional[Dict[str, JsonValue]]): The structured answer, if any.

        Returns:
            List[str]: The non-empty strings, empty when the key holds no list.
        """
        value = answer.get(key) if answer else None
        if not isinstance(value, list):
            return []
        found = [item for item in value if isinstance(item, str) and item]
        self.logger.debug("The answer lists %d entries under %s.", len(found), key)
        return found

    def _failure(self, answer: Optional[Dict[str, JsonValue]]) -> str:
        """Give the problem of a failed answer.

        Args:
            answer (Optional[Dict[str, JsonValue]]): The structured answer, if any.

        Returns:
            str: Its ``problem`` text, else a sentence that names the task.
        """
        text = answer.get(self.PROBLEM_KEY) if answer else None
        if isinstance(text, str) and text.strip():
            self.logger.debug("The failed answer of task %s gives its problem.", self.task.id)
            return text
        self.logger.debug("The failed answer of task %s gives no problem.", self.task.id)
        return f"The agent of task {self.task.id} failed."

    def _report(self, folder: Path, outcome: Optional[AgentResult]) -> None:
        """Record in ``PROGRESS.md`` that the run reported untrusted texts that asked it for an action.

        Args:
            folder (Path): The folder of the ticket.
            outcome (Optional[AgentResult]): The result of the run, if any.
        """
        report = UntrustedReport()
        entries = report.entries(outcome)
        if not entries:
            self.logger.debug("Task %s has no untrusted text to record.", self.task.id)
            return
        TicketProgressFile(folder).add_event(report.event(self.task.id, len(entries)))
        self.logger.info("Recorded %d untrusted texts reported by the run of task %s.", len(entries), self.task.id)

    async def _agent(self, worktree: Worktree) -> Optional[AgentResult]:
        """Run the agent in the worktree.

        Args:
            worktree (Worktree): The worktree of the task.

        Returns:
            Optional[AgentResult]: The result of the run, ``None`` when it set none.

        Raises:
            SEAgentRunError: If the agent cannot run or answer.
            SESandboxError: If the sandbox policy cannot be read.
        """
        prompt = WorkerPrompt().worker(self.ticket_id, self.task, self.instruction)
        builder = AgentRunRequestBuilder()
        kind = AgentKind(self.task.agent)
        limit = builder.turn_limit(self.adapter, builder.tier_for(kind))
        request = builder.build(self.task.id, kind, prompt, str(worktree.path), self.TIMEOUT_S, max_turns=limit)
        request = self.sandbox.apply(request)
        self.request = request
        self.logger.debug("Running the agent of task %s on tier %s.", self.task.id, request.tier.value)
        recorder = JournalRecorder(self.root / ".git", self.ticket_id)
        run = AgentRetryFactory(self.adapter, request, worktree, recorder=recorder).create()
        await run.execute()
        self.cause = run.cause
        if run.failed and run.cause is not None:
            self.final = True
            self.problem = self.RETRY_PROBLEM.format(task=self.task.id, cause=run.cause.value)
            self.logger.warning(
                "The agent of task %s ended without its result twice: %s.", self.task.id, run.cause.value
            )
        return run.result

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Create the worktree of the task.

        Raises:
            SEGitError: If the worktree cannot be created.
        """
        self.worktree = await WorktreeFolder(self.root, self.ticket_id).create(self.task.id)

    async def run(self) -> None:
        """Run the agent, save its hand-off, then load the tests of a test-writer that is done.

        Raises:
            SEGitError: If Git fails.
        """
        worktree = self.worktree
        if worktree is None:
            self.problem = f"Task {self.task.id} has no worktree."
            return
        started = datetime.now(UTC)
        outcome: Optional[AgentResult] = None
        failure = ""
        try:
            outcome = await self._agent(worktree)
        except (SEAgentRunError, SESandboxError) as error:
            self.logger.warning("The agent of task %s did not run: %s.", self.task.id, type(error).__name__)
            failure = str(error)
        ended = datetime.now(UTC)
        self.call = AgentCall.model_validate(
            {
                "call-id": f"{self.task.id}@{started:%Y%m%dT%H%M%S%fZ}",
                "task": self.task.id,
                "agent": self.task.agent,
                "started": started.replace(microsecond=0),
                "ended": ended.replace(microsecond=0),
                "tokens": outcome.output.tokens if outcome is not None else None,
            }
        )
        folder = self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id
        TicketTimings(folder).record(self.call)
        self.logger.debug("Recorded the agent call of task %s.", self.task.id)
        if self.request is not None:
            steps = TicketSteps(folder)
            steps.record(steps.step(self.call, self.request, self.adapter, None))
            self.logger.debug("Recorded the step of task %s.", self.task.id)
        self._report(folder, outcome)
        if self.final:
            return
        if failure:
            self.problem = failure
            return
        if outcome is None:
            self.problem = f"The agent of task {self.task.id} gave no result."
            return
        entries = outcome.output.result
        answer = None if entries is None else {entry.key: entry.value for entry in entries}
        raw = answer.get(AgentRun.STATUS_KEY) if answer else None
        if raw is not None and raw not in {kind.value for kind in AgentStatus}:
            self.logger.warning("The answer of task %s holds an unknown status.", self.task.id)
            self.problem = f"The agent of task {self.task.id} gave an answer with an unknown status."
            return
        match outcome.status:
            case AgentStatus.DONE:
                status = HandoffStatus.DONE
            case AgentStatus.BLOCKED:
                status = HandoffStatus.BLOCKED
            case AgentStatus.FAILED:
                self.problem = self._failure(answer)
                self.logger.warning("The agent of task %s failed.", self.task.id)
                return
        if (
            status == HandoffStatus.BLOCKED
            and self.instruction
            and FixRouter([self.task]).only_own(self.task.id, self._strings(self.BLOCKED_KEY, answer))
        ):
            status = HandoffStatus.DONE
            self.logger.info(
                "The fixer of task %s is blocked only by its own files, so it hands off as done.", self.task.id
            )
        files = HandoffFile(self.root, self.ticket_id)
        try:
            self.handoff = await files.save(
                worktree,
                status,
                self._strings(self.BLOCKED_KEY, answer),
                self._strings(self.ASSUMPTIONS_KEY, answer),
            )
        except (SEHandoffCommittedError, SEInvalidHandoffException) as error:
            self.logger.warning("No hand-off for task %s: %s.", self.task.id, type(error).__name__)
            self.problem = str(error)
            return
        if status == HandoffStatus.DONE and self.task.agent == self.TESTS_AGENT:
            text = await self.load.check(worktree.path, self.task)
            if text:
                await files.remove(self.task.id)
                self.handoff = None
                self.problem = text
                self.logger.warning("The tests of task %s do not load.", self.task.id)

    async def close(self) -> None:
        """Remove the worktree, or keep it when no hand-off was saved, safely when there is none."""
        if self.worktree is None:
            return
        folder = WorktreeFolder(self.root, self.ticket_id)
        if self.handoff is None:
            path = folder.keep.keep(self.worktree)
            self.logger.warning("Kept the worktree %s of task %s, which has no hand-off.", path, self.task.id)
            return
        await folder.remove(self.worktree)
