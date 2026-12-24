from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.owner.owner import TaskFindings
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.review.exception import SETicketReviewFixFailed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.factory.factory import TaskWorkerFactory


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
        self.logger = logger if logger else getLogger(__name__)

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
            SETicketReviewFixFailed: When a worker does not hand off, a fix is refused or the done report has not
                passed.
        """
        grouped = {item.task_id: item.findings for item in self.owners(findings)}
        fixed: List[str] = []
        for task in self.tasks:
            if task.id not in grouped:
                continue
            text = " ".join(f"{finding.file}: {finding.text}" for finding in grouped[task.id])
            instruction = self.INSTRUCTION.format(findings=text)
            adapter = self.adapter
            if self.routing is not None:
                kind = AgentKind(task.agent)
                adapter = self.routing.adapter_for(kind)
                self.logger.debug("The %s agent is routed to %s.", kind.value, self.routing.tool_for(kind))
            worker = TaskWorkerFactory(
                self.root, self.ticket_id, task, adapter, self.load, instruction=instruction
            ).create()
            await worker.execute()
            if worker.handoff is None or worker.handoff.status != HandoffStatus.DONE:
                self.logger.error("The fix of task %s gave no done hand-off.", task.id)
                raise SETicketReviewFixFailed(
                    worker.problem or f"The fix of task {task.id} gave no hand-off.", self.ACTION
                )
            fixed.append(task.id)
            self.logger.info("The task %s fixed its findings.", task.id)
        refused = await self.integration.integrate(fixed) if fixed else []
        if refused:
            self.logger.error("The fixes of %s were refused.", self.ticket_id)
            raise SETicketReviewFixFailed(
                f"The fixes of {', '.join(entry.task for entry in refused)} changed files outside their tasks.",
                self.ACTION,
            )
        report = await self.done.check(self.ticket_id)
        if not report.passed:
            self.logger.error("The done check of %s has not passed.", self.ticket_id)
            raise SETicketReviewFixFailed(
                f"The done check of {self.ticket_id} has not passed after the fixes.", self.ACTION
            )
        self.logger.info("The fix round of %s fixed %d tasks.", self.ticket_id, len(fixed))
        return fixed
