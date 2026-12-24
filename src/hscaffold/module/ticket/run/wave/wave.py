from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffMissingError,
    SEHandoffUnreadableError,
)
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.factory.factory import TaskWorkerFactory
from hscaffold.module.ticket.run.worker.worker import TaskWorker


class TicketWave:
    """The tasks of one wave, from their start to their integration, in rounds.

    Attributes:
        ATTEMPTS_MAX (ClassVar[int]): How many times a task may run before the run stops.
        POLL_INTERVAL_S (ClassVar[float]): The time a task waits for a free slot, in seconds.
        RETRY_EVENT (ClassVar[str]): The event of a task run again.
        FIX_EVENT (ClassVar[str]): The event of a file fixed by its owner for a blocked task.
        REFUSED_INSTRUCTION (ClassVar[str]): The instruction of a task whose patch was refused.
        FIXED_INSTRUCTION (ClassVar[str]): The instruction of a task whose blocking files were fixed.
        ACTION (ClassVar[str]): What to do when a task stops the run.
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        tasks (List[PlanTask]): Every task of the plan.
        adapter (AiToolAdapter): The adapter that runs the agents.
        recorder (JournalRecorder): The journal of the run.
        integration (TicketIntegration): The integration of the hand-offs.
        progress (TicketProgressFile): The progress file, where the events are written.
        load (TicketTestLoad): What checks that the tests of a test-writer load.
        limit (LimitGate): The limit of agents at once.
        routing (Optional[AgentRouting]): The tool of each agent kind, ``None`` when every worker runs on
            ``adapter``.
        running (int): The number of workers running now.
        reported (Set[Tuple[str, str]]): The skipped loadings already written as events.
        handoffs (HandoffFile): The hand-offs of the ticket.
        logger (Logger): The logger of the class.

    Notes:
        - The class is no runnable: ``complete`` is called by the run of the ticket.
        - **The count of running workers is read and raised with no ``await`` between**, so that the limit holds.
    """

    ATTEMPTS_MAX: ClassVar[int] = 2
    POLL_INTERVAL_S: ClassVar[float] = 1.0
    RETRY_EVENT: ClassVar[str] = "{task} is run again: {problem}"
    FIX_EVENT: ClassVar[str] = "{owner} fixed {path} for {task}"
    REFUSED_INSTRUCTION: ClassVar[str] = "Your patch changed files outside your task: {files}. Change only your files."
    FIXED_INSTRUCTION: ClassVar[str] = "The files that blocked you were fixed: {entries}. Continue your task."
    ACTION: ClassVar[str] = "Correct the cause, then run the ticket again."

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        tasks: List[PlanTask],
        adapter: AiToolAdapter,
        recorder: JournalRecorder,
        integration: TicketIntegration,
        progress: TicketProgressFile,
        load: TicketTestLoad,
        limit: LimitGate,
        routing: Optional[AgentRouting] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the wave runner.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            tasks (List[PlanTask]): Every task of the plan.
            adapter (AiToolAdapter): The adapter that runs the agents.
            recorder (JournalRecorder): The journal of the run.
            integration (TicketIntegration): The integration of the hand-offs.
            progress (TicketProgressFile): The progress file.
            load (TicketTestLoad): What checks that the tests of a test-writer load.
            limit (LimitGate): The limit of agents at once.
            routing (Optional[AgentRouting]): The tool of each agent kind, every worker on ``adapter`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket_id = ticket_id
        self.tasks = tasks
        self.adapter = adapter
        self.recorder = recorder
        self.integration = integration
        self.progress = progress
        self.load = load
        self.limit = limit
        self.routing = routing
        self.running = 0
        self.reported: Set[Tuple[str, str]] = set()
        self.handoffs = HandoffFile(root, ticket_id)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _state(self, task_id: str) -> Optional[JournalTaskState]:
        """Read the state of a task in the journal.

        Args:
            task_id (str): The id of the task.

        Returns:
            Optional[JournalTaskState]: The state, or ``None`` when the journal does not hold the task.
        """
        journal = self.recorder.journal()
        if journal is None:
            self.logger.warning("The run of %s has no journal.", self.ticket_id)
            return None
        return next((task.state for task in journal.tasks if task.id == task_id), None)

    def _task(self, task_id: str) -> PlanTask:
        """Find a task of the plan.

        Args:
            task_id (str): The id of the task.

        Returns:
            PlanTask: The task.

        Raises:
            SETicketRunTaskFailed: When the plan holds no such task.
        """
        for task in self.tasks:
            if task.id == task_id:
                return task
        self.logger.error("The plan of %s holds no task %s.", self.ticket_id, task_id)
        raise SETicketRunTaskFailed(f"The plan of {self.ticket_id} holds no task {task_id}.", self.ACTION)

    def _report(self) -> None:
        """Write each skipped loading as an event, once."""
        for task_id, text in self.load.skipped.items():
            if (task_id, text) not in self.reported:
                self.reported.add((task_id, text))
                self.progress.add_event(text)
                self.logger.debug("Reported the skipped loading of %s.", task_id)

    def _owner(self, path: str, task_id: str) -> Optional[str]:
        """Find the integrated task that owns a path.

        Args:
            path (str): The path a task is blocked by.
            task_id (str): The blocked task, whose own files are not an owner.

        Returns:
            Optional[str]: The owner, the task itself when it owns the path, or ``None`` without an integrated owner.
        """
        self.logger.debug("Looking for the owner of %s for %s.", path, task_id)
        for owner, files in self.integration.ownership.items():
            if path not in files:
                continue
            if owner == task_id:
                return owner
            if self._state(owner) == JournalTaskState.INTEGRATED:
                return owner
        return None

    def _entries(self, handoff_entries: List[str], task_id: str) -> Tuple[Dict[str, List[str]], List[str]]:
        """Group the entries of a blocked task by the task that owns their path.

        Args:
            handoff_entries (List[str]): The entries ``<path>: <change>``.
            task_id (str): The blocked task.

        Returns:
            Tuple[Dict[str, List[str]], List[str]]: The entries of each owner, and the paths with no owner.
        """
        self.logger.debug("Grouping %d entries of %s by owner.", len(handoff_entries), task_id)
        grouped: Dict[str, List[str]] = {}
        orphans: List[str] = []
        for entry in handoff_entries:
            path = entry.split(":", 1)[0].strip()
            owner = self._owner(path, task_id)
            if owner is None:
                orphans.append(path)
            else:
                grouped.setdefault(owner, []).append(entry)
        return grouped, orphans

    def _settle(self, worker: TaskWorker, task_id: str) -> Optional[JournalTaskState]:
        """Record the end of a worker in the journal and its assumptions in the progress file.

        Args:
            worker (TaskWorker): The worker that ended.
            task_id (str): The task it ran.

        Returns:
            Optional[JournalTaskState]: The state recorded.
        """
        handoff = worker.handoff
        self.logger.debug("The worker of %s ended.", task_id)
        if handoff is None:
            self.recorder.task_ended(task_id, JournalTaskState.FAILED)
            return JournalTaskState.FAILED
        if handoff.assumptions:
            self.progress.add_assumptions(handoff.assumptions)
        if handoff.status == HandoffStatus.BLOCKED:
            self.recorder.task_ended(task_id, JournalTaskState.BLOCKED, handoff.patch)
            return JournalTaskState.BLOCKED
        self.recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff.patch)
        return JournalTaskState.HANDED_OFF

    async def _resumable(self, task_id: str) -> bool:
        """Tell whether a handed-off task has a pending hand-off that is done.

        Args:
            task_id (str): The id of the task.

        Returns:
            bool: ``True`` when it can be integrated without an agent.
        """
        try:
            handoff = await self.handoffs.load(task_id)
        except (SEHandoffMissingError, SEHandoffUnreadableError):
            self.logger.warning("The hand-off of %s is missing or unreadable, so it runs again.", task_id)
            return False
        patch = await self.handoffs.patch_path(task_id)
        return handoff.status == HandoffStatus.DONE and patch.is_file()

    async def _slot(self) -> None:
        """Wait for the limit to let one more agent start, then count it."""
        while not self.limit.may_start(self.running):
            self.logger.debug("Waiting for a free slot with %d agents running.", self.running)
            await asyncio.sleep(self.POLL_INTERVAL_S)
        self.running += 1

    async def _worker(self, task: PlanTask, instruction: str, record: bool) -> TaskWorker:
        """Run the worker of one task within the limits.

        Args:
            task (PlanTask): The task to run.
            instruction (str): The instruction added to the prompt.
            record (bool): Whether the journal follows the task, which an integrated task does not.

        Returns:
            TaskWorker: The worker, once its worktree is closed.

        Raises:
            SERoutingToolMissingError: When the kind of the task has no tool, or its tool has no adapter.
        """
        await self._slot()
        self.logger.info("The task %s starts.", task.id)
        try:
            adapter = self.adapter
            tool: Optional[str] = None
            if self.routing is not None:
                kind = AgentKind(task.agent)
                tool = self.routing.tool_for(kind)
                adapter = self.routing.adapter_for(kind)
                self.logger.debug("The %s agent is routed to %s.", kind.value, tool)
            if record:
                self.recorder.task_started(task.id, tool)
            worker = TaskWorkerFactory(self.root, self.ticket_id, task, adapter, self.load, instruction).create()
            await worker.execute()
        finally:
            self.running -= 1
        if record:
            self._settle(worker, task.id)
        self._report()
        return worker

    async def _run(self, todo: Dict[str, str]) -> Dict[str, TaskWorker]:
        """Run tasks at once.

        Args:
            todo (Dict[str, str]): The instruction of each task to run.

        Returns:
            Dict[str, TaskWorker]: The worker of each task.

        Raises:
            BaseException: The first error of a worker, once every worker has closed its worktree.
        """
        ids = list(todo)
        outcomes = await asyncio.gather(
            *[self._worker(self._task(task_id), todo[task_id], True) for task_id in ids], return_exceptions=True
        )
        results: Dict[str, TaskWorker] = {}
        for task_id, outcome in zip(ids, outcomes, strict=True):
            if isinstance(outcome, BaseException):
                self.logger.error("The worker of %s raised %s.", task_id, type(outcome).__name__)
                raise outcome
            results[task_id] = outcome
        return results

    async def _fix(self, owner: str, task_id: str, entries: List[str]) -> str:
        """Run an integrated owner once more on the entries of a blocked task, then integrate it.

        Args:
            owner (str): The integrated task that owns the files.
            task_id (str): The blocked task.
            entries (List[str]): The entries ``<path>: <change>`` of its files.

        Returns:
            str: The problem, empty when the owner fixed its files.
        """
        worker = await self._worker(self._task(owner), "\n".join(entries), False)
        handoff = worker.handoff
        if handoff is None or handoff.status != HandoffStatus.DONE:
            problem = worker.problem or f"{owner} could not fix {', '.join(entries)}."
            self.logger.warning("The fix of %s for %s failed.", owner, task_id)
            return problem
        refusals = await self.integration.integrate([owner])
        refusal = next((entry for entry in refusals if entry.task == owner), None)
        if refusal is not None:
            self.logger.warning("The fix of %s for %s was refused.", owner, task_id)
            return f"The fix of {owner} changed files outside its task: {', '.join(refusal.files)}."
        for entry in entries:
            path = entry.split(":", 1)[0].strip()
            self.progress.add_event(self.FIX_EVENT.format(owner=owner, path=path, task=task_id))
        return ""

    async def _unblock(self, task_id: str, worker: TaskWorker) -> Tuple[str, bool]:
        """Send the files that block a task to their owners.

        Args:
            task_id (str): The blocked task.
            worker (TaskWorker): Its worker.

        Returns:
            Tuple[str, bool]: The instruction to run the task again with, or the problem, and whether it is final.
        """
        handoff = worker.handoff
        blocked_by = list(handoff.blocked_by) if handoff else []
        grouped, orphans = self._entries(blocked_by, task_id)
        if orphans:
            self.logger.warning("The task %s is blocked by files no integrated task owns.", task_id)
            return f"{task_id} is blocked by {', '.join(orphans)}, which no integrated task owns.", True
        for owner, entries in grouped.items():
            if owner == task_id:
                continue
            problem = await self._fix(owner, task_id, entries)
            if problem:
                return f"{task_id} is blocked by {', '.join(blocked_by)}: {problem}", False
        return self.FIXED_INSTRUCTION.format(entries="; ".join(blocked_by)), False

    async def _round(self, todo: Dict[str, str], attempts: Dict[str, int], failures: Dict[str, str]) -> Dict[str, str]:
        """Run the tasks of one round, integrate their hand-offs and decide what runs next.

        Args:
            todo (Dict[str, str]): The instruction of each task to run.
            attempts (Dict[str, int]): How many times each task has run, raised here.
            failures (Dict[str, str]): The problem of each task that stops the run, completed here.

        Returns:
            Dict[str, str]: The instruction of each task to run in the next round.
        """
        ready: List[str] = []
        running: Dict[str, str] = {}
        for task_id, instruction in todo.items():
            if self._state(task_id) == JournalTaskState.HANDED_OFF and await self._resumable(task_id):
                ready.append(task_id)
                self.logger.info("The task %s is integrated from its pending hand-off.", task_id)
            else:
                running[task_id] = instruction
        for task_id in running:
            attempts[task_id] = attempts.get(task_id, 0) + 1
        workers = await self._run(running)
        problems: Dict[str, str] = {}
        blocked: List[str] = []
        for task_id, worker in workers.items():
            if worker.handoff is None:
                problems[task_id] = worker.problem or f"Task {task_id} failed."
            else:
                ready.append(task_id)
                if worker.handoff.status == HandoffStatus.BLOCKED:
                    blocked.append(task_id)
        order = [task.id for task in self.tasks]
        ready.sort(key=order.index)
        refusals = await self.integration.integrate(ready) if ready else []
        for refusal in refusals:
            problems[refusal.task] = self.REFUSED_INSTRUCTION.format(files=", ".join(refusal.files))
            if refusal.task in blocked:
                blocked.remove(refusal.task)
        final: Set[str] = set()
        for task_id in blocked:
            problems[task_id], is_final = await self._unblock(task_id, workers[task_id])
            if is_final:
                final.add(task_id)
        for task_id, worker in workers.items():
            if worker.final:
                final.add(task_id)
        following: Dict[str, str] = {}
        for task_id in todo:
            if task_id not in problems:
                continue
            problem = problems[task_id]
            if task_id in final or attempts.get(task_id, 0) >= self.ATTEMPTS_MAX:
                failures[task_id] = problem
                self.logger.warning("The task %s stops the run.", task_id)
            else:
                following[task_id] = problem
                self.progress.add_event(self.RETRY_EVENT.format(task=task_id, problem=problem))
        return following

    ############################
    # Publicly Exposed Methods #
    ############################

    async def complete(self, wave: List[PlanTask]) -> None:
        """Run the tasks of one wave at once, within the limits, until each is integrated.

        Args:
            wave (List[PlanTask]): The tasks of the wave.

        Raises:
            SETicketRunTaskFailed: When a task failed, was refused or was blocked too many times, or is blocked by a
                file that no integrated task owns, once the other hand-offs are integrated.
        """
        todo = {task.id: "" for task in wave if self._state(task.id) != JournalTaskState.INTEGRATED}
        attempts: Dict[str, int] = {}
        failures: Dict[str, str] = {}
        while todo:
            todo = await self._round(todo, attempts, failures)
        self.logger.info("The wave of %d tasks ended with %d stopped.", len(wave), len(failures))
        if failures:
            cause = " ".join(f"{task_id}: {problem.rstrip('.')}." for task_id, problem in failures.items())
            self.logger.error("The tasks %s stop the run.", ", ".join(failures))
            raise SETicketRunTaskFailed(cause, self.ACTION)
