from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffMissingError,
    SEHandoffUnreadableError,
)
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.judgement import ClaimJudgement
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.integration.forward.forward import ForwardedChange
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.claim.claim import TicketClaims
from hscaffold.module.ticket.run.exception import (
    SETicketRunPlanChangeNeeded,
    SETicketRunRebuildNeeded,
    SETicketRunTaskFailed,
)
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.credit.credit import WaveCredit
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
        RETURNED_INSTRUCTION (ClassVar[str]): The instruction of a task whose claim was not proved.
        GIVEN_INSTRUCTION (ClassVar[str]): The instruction of a task given the file it claimed.
        HANDED_INSTRUCTION (ClassVar[str]): The instruction of a task whose claimed file went to another task.
        FORWARD_INSTRUCTION (ClassVar[str]): The instruction of an owner sent the change another task made.
        ACTION (ClassVar[str]): What to do when a task stops the run.
        REBUILD_ACTION (ClassVar[str]): What to do when the ticket must be rebuilt.
        PLAN_ACTION (ClassVar[str]): What to do when the plan must change.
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
        credit (WaveCredit): The credit share each agent takes before it starts and gives back once it ends.
        running (int): The number of workers running now.
        reported (Set[Tuple[str, str]]): The skipped loadings already written as events.
        handoffs (HandoffFile): The hand-offs of the ticket.
        claims (TicketClaims): The proof of the blocker claims.
        waiting (Dict[str, List[ClaimJudgement]]): The blocked tasks held until the owners of their files are
            integrated.
        held (List[ForwardedChange]): The forwarded changes whose owner is not integrated yet.
        logger (Logger): The logger of the class.

    Notes:
        - The class is no runnable: ``complete`` is called by the run of the ticket.
        - **The count of running workers is read and raised with no ``await`` between**, so that the limit holds.
        - **An agent takes its credit share first, then its slot**, so that one waiting for credit holds no slot.
    """

    ATTEMPTS_MAX: ClassVar[int] = 2
    POLL_INTERVAL_S: ClassVar[float] = 1.0
    RETRY_EVENT: ClassVar[str] = "{task} is run again: {problem}"
    FIX_EVENT: ClassVar[str] = "{owner} fixed {path} for {task}"
    REFUSED_INSTRUCTION: ClassVar[str] = "Your patch changed files outside your task: {files}. Change only your files."
    FIXED_INSTRUCTION: ClassVar[str] = "The files that blocked you were fixed: {entries}. Continue your task."
    RETURNED_INSTRUCTION: ClassVar[str] = "Your claim on {path} was not proved: {reason}"
    GIVEN_INSTRUCTION: ClassVar[str] = "The file {path} is now yours. Change it as your task needs."
    HANDED_INSTRUCTION: ClassVar[str] = "The file {path} is given to {owner}, which writes it. Continue your task."
    FORWARD_INSTRUCTION: ClassVar[str] = (
        "Task {task} changed {path}, a file of yours, in this way: {diff} Make the change if your task allows it."
    )
    ACTION: ClassVar[str] = "Correct the cause, then run the ticket again."
    REBUILD_ACTION: ClassVar[str] = "Rebuild the ticket on the development branch, then run it again."
    PLAN_ACTION: ClassVar[str] = "Change the plan, have it approved, then run the ticket again."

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
        claims: Optional[TicketClaims] = None,
        credit: Optional[CreditCheck] = None,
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
            claims (Optional[TicketClaims]): The proof of the claims, a new one for the ticket when ``None``.
            credit (Optional[CreditCheck]): The credit check, built from ``harness.yaml`` when ``None``.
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
        self.credit = WaveCredit(root, recorder, adapter, routing, credit)
        self.running = 0
        self.reported: Set[Tuple[str, str]] = set()
        self.handoffs = HandoffFile(root, ticket_id)
        self.claims = claims if claims else TicketClaims(root, ticket_id, tasks, integration, load)
        self.waiting: Dict[str, List[ClaimJudgement]] = {}
        self.held: List[ForwardedChange] = []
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

    def _entry(self, claim: BlockerClaim) -> str:
        """Write a claim as the entry ``<path>: <change>`` its owner is sent.

        Args:
            claim (BlockerClaim): The claim.

        Returns:
            str: The entry, the path alone when the claim says no change.
        """
        return f"{claim.file}: {claim.change}" if claim.change else claim.file

    def _owners(self, judgements: List[ClaimJudgement]) -> Dict[str, List[str]]:
        """Group the entries to fix by the owner of their file.

        Args:
            judgements (List[ClaimJudgement]): The judgements of one blocked task.

        Returns:
            Dict[str, List[str]]: The entries of each owner.
        """
        grouped: Dict[str, List[str]] = {}
        for judgement in judgements:
            if judgement.decision == ClaimDecision.FIX and judgement.owner is not None:
                grouped.setdefault(judgement.owner, []).append(self._entry(judgement.proof.claim))
        self.logger.debug("The claims to fix go to %d owners.", len(grouped))
        return grouped

    def _taken(self, judgement: ClaimJudgement) -> ClaimJudgement:
        """Give the file of a judgement to its new owner, unless a task has taken it since it was judged.

        Args:
            judgement (ClaimJudgement): The judgement of a claim.

        Returns:
            ClaimJudgement: The judgement, a fix by the owner when another task now owns the file.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no task of the new owner.
            SETicketRunDocumentClaimed: When the new owner would be given a document of the ticket.
        """
        if judgement.decision != ClaimDecision.GIVE:
            return judgement
        claim = judgement.proof.claim
        owner = FileOwnership(self.integration.ownership).owner(claim.file)
        if owner is None:
            self.claims.give(judgement)
        elif owner == claim.task:
            self.logger.debug("The task %s already owns %s.", claim.task, claim.file)
        elif owner != judgement.owner:
            self.logger.info("The file %s is now one of %s, which fixes it.", claim.file, owner)
            return judgement.model_copy(update={"decision": ClaimDecision.FIX, "owner": owner})
        return judgement

    def _instruction(self, task_id: str, blocked_by: List[str], judgements: List[ClaimJudgement]) -> str:
        """Write the instruction a blocked task is run again with.

        Args:
            task_id (str): The blocked task.
            blocked_by (List[str]): The entries of its hand-off.
            judgements (List[ClaimJudgement]): The judgements of its claims.

        Returns:
            str: One sentence for each returned or given file, and one for the fixed files.
        """
        parts: List[str] = []
        fixed: List[str] = []
        for judgement in judgements:
            path = judgement.proof.claim.file
            match judgement.decision:
                case ClaimDecision.RETURN:
                    parts.append(self.RETURNED_INSTRUCTION.format(path=path, reason=judgement.reason))
                case ClaimDecision.GIVE if judgement.owner == task_id:
                    parts.append(self.GIVEN_INSTRUCTION.format(path=path))
                case ClaimDecision.GIVE:
                    parts.append(self.HANDED_INSTRUCTION.format(path=path, owner=judgement.owner))
                case ClaimDecision.FIX:
                    fixed.append(self._entry(judgement.proof.claim))
        if fixed or not parts:
            parts.append(self.FIXED_INSTRUCTION.format(entries="; ".join(fixed or blocked_by)))
        self.logger.debug("The task %s gets %d instructions.", task_id, len(parts))
        return " ".join(dict.fromkeys(parts))

    def _unblock(
        self, task_id: str, blocked_by: List[str], judgements: List[ClaimJudgement], stopped: Set[ClaimDecision]
    ) -> Optional[Tuple[str, bool]]:
        """Act on the judgements of a blocked task, holding it when an owner has files to fix.

        Args:
            task_id (str): The blocked task.
            blocked_by (List[str]): The entries of its hand-off.
            judgements (List[ClaimJudgement]): The judgements of its claims.
            stopped (Set[ClaimDecision]): The stopping decisions of the wave, completed here.

        Returns:
            Optional[Tuple[str, bool]]: The instruction to run the task again with, or the problem, and whether it is
                final. ``None`` when the task is held in ``waiting``.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no task of a new owner.
            SETicketRunDocumentClaimed: When a new owner would be given a document of the ticket.
        """
        if blocked_by and not judgements:
            paths = ", ".join(entry.split(":", 1)[0].strip() for entry in blocked_by)
            self.logger.warning("The task %s is blocked by entries that name no file.", task_id)
            return f"{task_id} is blocked by {paths}, which no integrated task owns.", True
        stops = [judgement for judgement in judgements if judgement.stops]
        if stops:
            stopped.update(judgement.decision for judgement in stops)
            self.logger.warning("A claim of task %s stops the run.", task_id)
            return " ".join(dict.fromkeys(judgement.reason for judgement in stops)), True
        acted = [self._taken(judgement) for judgement in judgements]
        if self._owners(acted):
            self.waiting[task_id] = acted
            self.logger.debug("The task %s waits for the owners of its files.", task_id)
            return None
        return self._instruction(task_id, blocked_by, acted), False

    def _never_runs(self, owner: str, task_id: str, following: Dict[str, str]) -> bool:
        """Tell whether an owner that is not integrated will never be, for the task that waits for it.

        Args:
            owner (str): The owner.
            task_id (str): The waiting task.
            following (Dict[str, str]): The tasks of the next round.

        Returns:
            bool: ``True`` when the owner is not to run again, or waits itself on ``task_id``.
        """
        seen: Set[str] = set()
        left = [owner]
        while left:
            current = left.pop()
            if current == task_id:
                self.logger.debug("The task %s and %s wait for each other.", task_id, owner)
                return True
            if current in self.waiting and current not in seen:
                seen.add(current)
                left.extend(
                    name
                    for name in self._owners(self.waiting[current])
                    if self._state(name) != JournalTaskState.INTEGRATED
                )
        self.logger.debug("Checked whether %s will run for %s.", owner, task_id)
        return owner not in following and owner not in self.waiting

    def _conclude(
        self,
        task_id: str,
        problem: str,
        is_final: bool,
        attempts: Dict[str, int],
        failures: Dict[str, str],
        following: Dict[str, str],
    ) -> None:
        """Run a task again with its problem, or stop the run for it.

        Args:
            task_id (str): The task.
            problem (str): Its problem, or the instruction to run it again with.
            is_final (bool): Whether it is not to run again.
            attempts (Dict[str, int]): How many times each task has run.
            failures (Dict[str, str]): The problem of each task that stops the run, completed here.
            following (Dict[str, str]): The tasks of the next round, completed here.
        """
        if is_final or attempts.get(task_id, 0) >= self.ATTEMPTS_MAX:
            failures[task_id] = problem
            self.logger.warning("The task %s stops the run.", task_id)
        else:
            following[task_id] = problem
            self.progress.add_event(self.RETRY_EVENT.format(task=task_id, problem=problem))
            self.logger.info("The task %s is run again.", task_id)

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
        """Run the worker of one task within the credit and the limits.

        Args:
            task (PlanTask): The task to run.
            instruction (str): The instruction added to the prompt.
            record (bool): Whether the journal follows the task, which an integrated task does not.

        Returns:
            TaskWorker: The worker, once its worktree is closed.

        Raises:
            SERoutingToolMissingError: When the kind of the task has no tool, or its tool has no adapter.
            SECreditGrantInvalidProvider: When the provider of the kind is not a provider id.
            SETicketConfigRefused: When ``harness.yaml`` exists but cannot be used.
            SETicketModuleOff: When ``modules.tickets`` is false.

        Notes:
            - The credit share is taken before the slot, and given back whatever the outcome, a cancellation included.
        """
        kind = AgentKind(task.agent)
        grant = await self.credit.take(task.id, kind, record)
        try:
            await self._slot()
            self.logger.info("The task %s starts.", task.id)
            try:
                adapter = self.adapter
                tool: Optional[str] = None
                if self.routing is not None:
                    tool = self.routing.tool_for(kind)
                    adapter = self.routing.adapter_for(kind)
                    self.logger.debug("The %s agent is routed to %s.", kind.value, tool)
                if record:
                    self.recorder.task_started(task.id, tool)
                worker = TaskWorkerFactory(self.root, self.ticket_id, task, adapter, self.load, instruction).create()
                await worker.execute()
            finally:
                self.running -= 1
        finally:
            self.credit.give_back(grant)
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
        """Run an integrated owner once more on the entries of another task, then integrate it.

        Args:
            owner (str): The integrated task that owns the files.
            task_id (str): The task the files are fixed for.
            entries (List[str]): The entries ``<path>: <change>`` of its files.

        Returns:
            str: The problem, empty when the owner fixed its files.
        """
        paths = [entry.split(":", 1)[0].strip() for entry in entries]
        worker = await self._worker(self._task(owner), "\n".join(entries), False)
        handoff = worker.handoff
        if handoff is None or handoff.status != HandoffStatus.DONE:
            problem = worker.problem or f"{owner} could not fix {', '.join(paths)}."
            self.logger.warning("The fix of %s for %s failed.", owner, task_id)
            return problem
        refusals = await self.integration.integrate([owner])
        refusal = next((entry for entry in refusals if entry.task == owner), None)
        if refusal is not None:
            self.logger.warning("The fix of %s for %s was refused.", owner, task_id)
            return f"The fix of {owner} changed files outside its task: {', '.join(refusal.files)}."
        for path in paths:
            self.progress.add_event(self.FIX_EVENT.format(owner=owner, path=path, task=task_id))
        self.logger.info("The task %s fixed %d files for %s.", owner, len(paths), task_id)
        return ""

    async def _release(
        self,
        wave: List[str],
        blocked: Dict[str, List[str]],
        attempts: Dict[str, int],
        failures: Dict[str, str],
        following: Dict[str, str],
    ) -> None:
        """Fix the files of each held task whose owners are integrated, and stop those whose owner will not be.

        Args:
            wave (List[str]): The held tasks to look at, in plan order.
            blocked (Dict[str, List[str]]): The entries of the hand-off of each held task.
            attempts (Dict[str, int]): How many times each task has run.
            failures (Dict[str, str]): The problem of each task that stops the run, completed here.
            following (Dict[str, str]): The tasks of the next round, completed here.
        """
        changed = True
        while changed:
            changed = False
            for task_id in [name for name in wave if name in self.waiting]:
                judgements = self.waiting[task_id]
                owners = self._owners(judgements)
                pending = [name for name in owners if self._state(name) != JournalTaskState.INTEGRATED]
                lost = [name for name in pending if self._never_runs(name, task_id, following)]
                if pending and not lost:
                    continue
                del self.waiting[task_id]
                changed = True
                if lost:
                    paths = ", ".join(entry.split(":", 1)[0] for name in lost for entry in owners[name])
                    problem = f"{task_id} is blocked by {paths}, which no integrated task owns."
                    self._conclude(task_id, problem, True, attempts, failures, following)
                    continue
                problem = ""
                for owner, entries in owners.items():
                    problem = await self._fix(owner, task_id, entries)
                    if problem:
                        problem = f"{task_id} is blocked by {', '.join(blocked[task_id])}: {problem}"
                        break
                instruction = problem or self._instruction(task_id, blocked[task_id], judgements)
                self._conclude(task_id, instruction, False, attempts, failures, following)
        self.logger.debug("%d tasks are still held.", len(self.waiting))

    async def _forward(self, failures: Dict[str, str], following: Dict[str, str]) -> None:
        """Send each held change to its owner once the owner is integrated.

        Args:
            failures (Dict[str, str]): The problem of each task that stops the run, completed here.
            following (Dict[str, str]): The tasks of the next round, without those that stop the run.

        Notes:
            - The same file of the same task is sent ``ATTEMPTS_MAX`` times at most, so that two owners never send
              changes to each other without end.
        """
        sent: Dict[Tuple[str, str], int] = {}
        while True:
            change = next((c for c in self.held if self._state(c.owner) == JournalTaskState.INTEGRATED), None)
            if change is None:
                break
            self.held.remove(change)
            key = (change.task, change.file)
            sent[key] = sent.get(key, 0) + 1
            if sent[key] > self.ATTEMPTS_MAX:
                problem = f"The change of {change.file} was forwarded too many times."
            else:
                text = self.FORWARD_INSTRUCTION.format(task=change.task, path=change.file, diff=change.diff)
                problem = await self._fix(change.owner, change.task, [f"{change.file}: {text}"])
                self.held.extend(self.integration.take_forwarded())
            if problem:
                failures[change.task] = problem
                following.pop(change.task, None)
                self.waiting.pop(change.task, None)
                self.logger.warning("A forwarded change of task %s stops the run.", change.task)
        self.logger.debug("%d forwarded changes are still held.", len(self.held))

    async def _round(
        self,
        todo: Dict[str, str],
        attempts: Dict[str, int],
        failures: Dict[str, str],
        entries: Dict[str, List[str]],
        stopped: Set[ClaimDecision],
    ) -> Dict[str, str]:
        """Run the tasks of one round, integrate their hand-offs and decide what runs next.

        Args:
            todo (Dict[str, str]): The instruction of each task to run.
            attempts (Dict[str, int]): How many times each task has run, raised here.
            failures (Dict[str, str]): The problem of each task that stops the run, completed here.
            entries (Dict[str, List[str]]): The entries of the last blocked hand-off of each task, completed here.
            stopped (Set[ClaimDecision]): The stopping decisions of the wave, completed here.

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
                    entries[task_id] = list(worker.handoff.blocked_by)
        order = [task.id for task in self.tasks]
        ready.sort(key=order.index)
        blocked.sort(key=order.index)
        self.claims.next_round()
        judged = {task_id: await self.claims.judge(task_id, entries[task_id]) for task_id in blocked}
        refusals = await self.integration.integrate(ready) if ready else []
        self.held.extend(self.integration.take_forwarded())
        for refusal in refusals:
            problems[refusal.task] = self.REFUSED_INSTRUCTION.format(files=", ".join(refusal.files))
            judged.pop(refusal.task, None)
        final: Set[str] = {task_id for task_id, worker in workers.items() if worker.final}
        for task_id, judgements in judged.items():
            outcome = self._unblock(task_id, entries[task_id], judgements, stopped)
            if outcome is None:
                continue
            problems[task_id] = outcome[0]
            if outcome[1]:
                final.add(task_id)
        following: Dict[str, str] = {}
        for task_id in todo:
            if task_id in problems:
                self._conclude(task_id, problems[task_id], task_id in final, attempts, failures, following)
        await self._release(order, entries, attempts, failures, following)
        await self._forward(failures, following)
        return following

    ############################
    # Publicly Exposed Methods #
    ############################

    async def complete(self, wave: List[PlanTask]) -> None:
        """Run the tasks of one wave at once, within the limits, until each is integrated.

        Args:
            wave (List[PlanTask]): The tasks of the wave.

        Raises:
            SETicketRunRebuildNeeded: When a claimed file no task owns changed on the development branch.
            SETicketRunPlanChangeNeeded: When a proved claim asks for a file that no task may take.
            SETicketRunTaskFailed: When a task failed, was refused or was blocked too many times, or is blocked by a
                file that no integrated task owns, once the other hand-offs are integrated.
        """
        todo = {task.id: "" for task in wave if self._state(task.id) != JournalTaskState.INTEGRATED}
        attempts: Dict[str, int] = {}
        failures: Dict[str, str] = {}
        entries: Dict[str, List[str]] = {}
        stopped: Set[ClaimDecision] = set()
        self.waiting = {}
        while todo:
            todo = await self._round(todo, attempts, failures, entries, stopped)
        self.logger.info("The wave of %d tasks ended with %d stopped.", len(wave), len(failures))
        if failures:
            cause = " ".join(f"{task_id}: {problem.rstrip('.')}." for task_id, problem in failures.items())
            names = ", ".join(failures)
            if ClaimDecision.STOP_REBUILD in stopped:
                self.logger.error("The tasks %s stop the run for a rebuild.", names)
                raise SETicketRunRebuildNeeded(cause, self.REBUILD_ACTION)
            if ClaimDecision.STOP_PLAN in stopped:
                self.logger.error("The tasks %s stop the run for a plan change.", names)
                raise SETicketRunPlanChangeNeeded(cause, self.PLAN_ACTION)
            self.logger.error("The tasks %s stop the run.", names)
            raise SETicketRunTaskFailed(cause, self.ACTION)
