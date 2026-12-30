from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.owner.owner import TaskFindings
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.review.exception import SETicketReviewFixFailed
from hscaffold.module.ticket.run.claim.claim import TicketClaims
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from hscaffold.module.ticket.run.worker.factory.factory import TaskWorkerFactory
from hscaffold.module.ticket.run.worker.worker import TaskWorker


class ReviewFixRound:
    """One fix round of a review: the blocking findings go to the owners of their files (UC-F5-06).

    Attributes:
        INSTRUCTION (ClassVar[str]): The instruction of a fixer, with the findings it owns.
        ACTION (ClassVar[str]): What to do when the round fails.
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        tasks (List[PlanTask]): Every task of the plan, in plan order.
        adapter (AiToolAdapter): The adapter that runs the agents.
        load (TicketTestLoad): What checks that the tests of a test-writer load.
        integration (TicketIntegration): The integration of the hand-offs.
        done (DoneCheck): The done check run after the fixes.
        routing (Optional[AgentRouting]): The tool of each agent kind, ``None`` when every fixer runs on
            ``adapter``.
        claims (Optional[TicketClaims]): The proof of the blocker claims, ``None`` until a fixer is blocked when
            none was given.
        logger (Logger): The logger of the class.

    Notes:
        - The class is no runnable: ``fix`` is called by the review of the ticket.
        - **Nothing is committed**: the fixes stay in the working tree.
        - The owner is the first task in plan order, retries are T5.24.
    """

    INSTRUCTION: ClassVar[str] = "Fix these blocking review findings, and only them: {findings}"
    ACTION: ClassVar[str] = "Correct the cause, then review the ticket again."

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        tasks: List[PlanTask],
        adapter: AiToolAdapter,
        load: TicketTestLoad,
        integration: TicketIntegration,
        done: Optional[DoneCheck] = None,
        routing: Optional[AgentRouting] = None,
        claims: Optional[TicketClaims] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the fix round.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            tasks (List[PlanTask]): Every task of the plan, in plan order.
            adapter (AiToolAdapter): The adapter that runs the agents.
            load (TicketTestLoad): What checks that the tests of a test-writer load.
            integration (TicketIntegration): The integration of the hand-offs.
            done (Optional[DoneCheck]): The done check, a new one on ``root`` when ``None``.
            routing (Optional[AgentRouting]): The tool of each agent kind, every fixer on ``adapter`` when ``None``.
            claims (Optional[TicketClaims]): The proof of the claims, a new one for the ticket when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket_id = ticket_id
        self.tasks = tasks
        self.adapter = adapter
        self.load = load
        self.integration = integration
        self.done = done if done else DoneCheck(root)
        self.routing = routing
        self.claims = claims
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _task(self, task_id: str) -> PlanTask:
        """Find a task of the plan.

        Args:
            task_id (str): The id of the task.

        Returns:
            PlanTask: The task.

        Raises:
            SETicketReviewFixFailed: When the plan holds no such task.
        """
        for task in self.tasks:
            if task.id == task_id:
                return task
        self.logger.error("The plan of %s holds no task %s.", self.ticket_id, task_id)
        raise SETicketReviewFixFailed(f"The plan of {self.ticket_id} holds no task {task_id}.", self.ACTION)

    def _check(self, task_id: str, worker: TaskWorker) -> None:
        """Refuse a worker that gave no done hand-off.

        Args:
            task_id (str): The task it ran.
            worker (TaskWorker): The worker that ended.

        Raises:
            SETicketReviewFixFailed: When the hand-off is missing or blocked.
        """
        handoff = worker.handoff
        if handoff is not None and handoff.status == HandoffStatus.DONE:
            self.logger.debug("The task %s handed off.", task_id)
            return
        if handoff is not None and handoff.blocked_by:
            self.logger.error("The task %s is blocked again, so its fix stops.", task_id)
            raise SETicketReviewFixFailed(
                f"The fix of task {task_id} is blocked by {', '.join(handoff.blocked_by)}.", self.ACTION
            )
        self.logger.error("The fix of task %s gave no done hand-off.", task_id)
        raise SETicketReviewFixFailed(worker.problem or f"The fix of task {task_id} gave no hand-off.", self.ACTION)

    async def _worker(self, task: PlanTask, instruction: str) -> TaskWorker:
        """Run the worker of one task, on the tool its kind is routed to.

        Args:
            task (PlanTask): The task to run.
            instruction (str): The instruction added to the prompt.

        Returns:
            TaskWorker: The worker, once its worktree is closed.

        Raises:
            SERoutingToolMissingError: When the kind of the task has no tool, or its tool has no adapter.
        """
        adapter = self.adapter
        if self.routing is not None:
            kind = AgentKind(task.agent)
            adapter = self.routing.adapter_for(kind)
            self.logger.debug("The %s agent is routed to %s.", kind.value, self.routing.tool_for(kind))
        worker = TaskWorkerFactory(
            self.root, self.ticket_id, task, adapter, self.load, instruction=instruction
        ).create()
        await worker.execute()
        self.logger.info("The worker of %s ended.", task.id)
        return worker

    async def _integrate(self, task_ids: List[str]) -> None:
        """Integrate the pending hand-offs of fixers.

        Args:
            task_ids (List[str]): The tasks, in order.

        Raises:
            SETicketReviewFixFailed: When a hand-off is refused.
        """
        refused = await self.integration.integrate(task_ids) if task_ids else []
        if refused:
            self.logger.error("The fixes of %s were refused.", self.ticket_id)
            raise SETicketReviewFixFailed(
                f"The fixes of {', '.join(entry.task for entry in refused)} changed files outside their tasks.",
                self.ACTION,
            )
        self.logger.debug("Integrated %d fixes.", len(task_ids))

    async def _owner_fix(self, owner: str, entries: List[str]) -> None:
        """Run the owner of files once on their entries, then integrate it.

        Args:
            owner (str): The task that owns the files.
            entries (List[str]): The entries ``<path>: <change>``.

        Raises:
            SERoutingToolMissingError: When the kind of the owner has no tool, or its tool has no adapter.
            SETicketReviewFixFailed: When the owner does not hand off or its fix is refused.
        """
        worker = await self._worker(self._task(owner), "\n".join(entries))
        self._check(owner, worker)
        await self._integrate([owner])
        self.logger.info("The task %s fixed %d entries of another task.", owner, len(entries))

    async def _unblock(self, task: PlanTask, blocked_by: List[str], instruction: str, pending: List[str]) -> TaskWorker:
        """Prove the claims of a blocked fixer, act on them and run it once more.

        Args:
            task (PlanTask): The blocked task.
            blocked_by (List[str]): The entries of its hand-off.
            instruction (str): The instruction of its first run.
            pending (List[str]): The fixers not integrated yet, integrated and emptied before an owner runs.

        Returns:
            TaskWorker: The worker of the second run.

        Raises:
            SERoutingToolMissingError: When the kind of a task has no tool, or its tool has no adapter.
            SETicketReviewFixFailed: When a claim stops the run, or an owner does not fix its files.
        """
        if self.claims is None:
            self.claims = TicketClaims(self.root, self.ticket_id, self.tasks, self.integration, self.load)
        claims = self.claims
        claims.next_round()
        judgements = await claims.judge(task.id, blocked_by)
        reasons = [judgement.reason for judgement in judgements if judgement.stops]
        if reasons or not judgements:
            self.logger.error("The claims of task %s stop the fix round.", task.id)
            raise SETicketReviewFixFailed(
                " ".join(dict.fromkeys(reasons)) or f"The fix of task {task.id} is blocked by {', '.join(blocked_by)}.",
                self.ACTION,
            )
        notes: List[str] = []
        owners: Dict[str, List[str]] = {}
        for judgement in judgements:
            claim = judgement.proof.claim
            match judgement.decision:
                case ClaimDecision.FIX if judgement.owner is not None:
                    entry = f"{claim.file}: {claim.change}" if claim.change else claim.file
                    owners.setdefault(judgement.owner, []).append(entry)
                case ClaimDecision.GIVE:
                    claims.give(judgement)
                    if judgement.owner == task.id:
                        notes.append(TicketWave.GIVEN_INSTRUCTION.format(path=claim.file))
                    else:
                        notes.append(TicketWave.HANDED_INSTRUCTION.format(path=claim.file, owner=judgement.owner))
                case ClaimDecision.RETURN:
                    notes.append(TicketWave.RETURNED_INSTRUCTION.format(path=claim.file, reason=judgement.reason))
        if owners:
            await self._integrate(pending)
            pending.clear()
        for owner, entries in owners.items():
            await self._owner_fix(owner, entries)
        if owners or not notes:
            entries = [entry for listed in owners.values() for entry in listed] or blocked_by
            notes.append(TicketWave.FIXED_INSTRUCTION.format(entries="; ".join(entries)))
        self.logger.info("The task %s is run once more after %d claims.", task.id, len(judgements))
        return await self._worker(task, " ".join([instruction, *dict.fromkeys(notes)]))

    async def _forward(self) -> None:
        """Send each forwarded change to the owner of its file, which runs once.

        Raises:
            SERoutingToolMissingError: When the kind of an owner has no tool, or its tool has no adapter.
            SETicketReviewFixFailed: When an owner does not fix its files, or its own fix forwards a change.
        """
        grouped: Dict[str, List[str]] = {}
        for change in self.integration.take_forwarded():
            text = TicketWave.FORWARD_INSTRUCTION.format(task=change.task, path=change.file, diff=change.diff)
            grouped.setdefault(change.owner, []).append(f"{change.file}: {text}")
        for owner, entries in grouped.items():
            await self._owner_fix(owner, entries)
        left = self.integration.take_forwarded()
        if left:
            self.logger.error("The owners of %s changed files of other tasks.", self.ticket_id)
            raise SETicketReviewFixFailed(
                f"The changes to {', '.join(change.file for change in left)} were forwarded twice.", self.ACTION
            )
        self.logger.debug("Forwarded changes reached %d owners.", len(grouped))

    ############################
    # Publicly Exposed Methods #
    ############################

    def owners(self, findings: List[ReviewFinding]) -> List[TaskFindings]:
        """Group the findings by the first task in plan order that owns their file.

        Args:
            findings (List[ReviewFinding]): The blocking findings.

        Returns:
            List[TaskFindings]: The findings of each owning task, in plan order.
        """
        grouped: Dict[str, List[ReviewFinding]] = {}
        for finding in findings:
            if finding.file is None:
                self.logger.warning("A finding of %s names no file, so no task fixes it.", self.ticket_id)
                continue
            owner = next((task.id for task in self.tasks if finding.file in task.files), None)
            if owner is None:
                self.logger.warning("No task of %s owns %s, so no task fixes it.", self.ticket_id, finding.file)
                continue
            grouped.setdefault(owner, []).append(finding)
        self.logger.debug("The findings go to %d owners.", len(grouped))
        return [TaskFindings(task_id=task.id, findings=grouped[task.id]) for task in self.tasks if task.id in grouped]

    async def fix(self, findings: List[ReviewFinding]) -> List[str]:
        """Send the findings to their owners, integrate the fixes and run the done check.

        Args:
            findings (List[ReviewFinding]): The blocking findings.

        Returns:
            List[str]: The ids of the tasks that fixed their files.

        Raises:
            SERoutingToolMissingError: When the kind of a task has no tool, or its tool has no adapter.
            SETicketReviewFixFailed: When a worker does not hand off, a claim stops the round, a fix is refused or
                the done report has not passed.
        """
        grouped = {item.task_id: item.findings for item in self.owners(findings)}
        fixed: List[str] = []
        pending: List[str] = []
        for task in self.tasks:
            if task.id not in grouped:
                continue
            text = " ".join(f"{finding.file}: {finding.text}" for finding in grouped[task.id])
            instruction = self.INSTRUCTION.format(findings=text)
            worker = await self._worker(task, instruction)
            if worker.handoff is not None and worker.handoff.status == HandoffStatus.BLOCKED:
                worker = await self._unblock(task, list(worker.handoff.blocked_by), instruction, pending)
            self._check(task.id, worker)
            fixed.append(task.id)
            pending.append(task.id)
            self.logger.info("The task %s fixed its findings.", task.id)
        await self._integrate(pending)
        await self._forward()
        report = await self.done.check(self.ticket_id)
        if not report.passed:
            self.logger.error("The done check of %s has not passed.", self.ticket_id)
            raise SETicketReviewFixFailed(
                f"The done check of {self.ticket_id} has not passed after the fixes.", self.ACTION
            )
        self.logger.info("The fix round of %s fixed %d tasks.", self.ticket_id, len(fixed))
        return fixed
