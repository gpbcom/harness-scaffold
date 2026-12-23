from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.exception import SEApprovalError
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.group.group import TicketGroup
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.gate.gate import TicketRunGate


class TicketGroupApproval(TicketFlow):
    """The flow of ``hscaffold ticket approve <refs>``: approve once the awaiting plans that pass their check.

    Attributes:
        QUESTION (ClassVar[str]): The question asked once for the whole group.
        YES (ClassVar[Tuple[str, ...]]): The answers that approve, in lower case.
        NO_PLAN_PROBLEM (ClassVar[str]): The problem of a ticket without a plan.
        STALE_PROBLEM (ClassVar[str]): The problem of a plan whose view is not its json block's.
        root (Path): The project root.
        console (TerminalConsole): The console of the flow.
        logger (Logger): The logger of the flow.
        group (TicketGroup): The resolver of the group.
        guard (Optional[ApprovalGuard]): The approval guard, ``None`` until the first approval needs it.
        approved (List[str]): The tickets approved by the last call.
        refused (Dict[str, str]): The problem of each refused ticket.
        kept (List[str]): The tickets whose plan was already approved.
        left_out (List[str]): The done tickets left out.

    Notes:
        - **No agent approves the group**: only the person's answer does.
    """

    QUESTION: ClassVar[str] = "Approve the plans of {tickets}? Answer yes to approve."
    YES: ClassVar[Tuple[str, ...]] = ("y", "yes")
    NO_PLAN_PROBLEM: ClassVar[str] = "it has no plan"
    STALE_PROBLEM: ClassVar[str] = "its view is not that of its json block"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        group: Optional[TicketGroup] = None,
        guard: Optional[ApprovalGuard] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            group (Optional[TicketGroup]): The group resolver, a new one when ``None``.
            guard (Optional[ApprovalGuard]): The approval guard, built on first need when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.group = group if group else TicketGroup(root, self.console)
        self.guard = guard
        self.approved: List[str] = []
        self.refused: Dict[str, str] = {}
        self.kept: List[str] = []
        self.left_out: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def problem(self, ticket_id: str) -> Optional[str]:
        """Check the plan of a ticket.

        Args:
            ticket_id (str): The ticket.

        Returns:
            Optional[str]: ``None`` when the plan passes its check, else what fails.
        """
        plan = TicketPlanFile(self.folder(ticket_id), console=self.console)
        if not plan.exists():
            self.logger.debug("%s has no plan.", ticket_id)
            return self.NO_PLAN_PROBLEM
        try:
            tasks = plan.tasks()
            plan.waves()
            current = plan.current()
        except SETicketPlanUnreadable as error:
            self.logger.debug("The plan of %s is unreadable.", ticket_id)
            return error.cause
        if not current:
            self.logger.debug("The plan of %s is stale.", ticket_id)
            return self.STALE_PROBLEM
        missing = TicketRunGate(self.root, self.console).missing_paths(ticket_id, tasks)
        if missing:
            self.logger.debug("The plan of %s names %d missing paths.", ticket_id, len(missing))
            return f"its tasks name paths that do not exist: {', '.join(missing)}"
        return None

    async def approve(self, refs: Sequence[str]) -> ExitCode:
        """Approve the awaiting plans of the group that pass their check, once the person agrees.

        Args:
            refs (Sequence[str]): The references: ticket IDs, epics and phases.

        Returns:
            ExitCode: ``FAILURE`` when any plan is refused, else ``SUCCESS``.

        Raises:
            SEApprovalByAgent: When an agent runs the command, before anything is resolved or written.
        """
        guard = self.guard if self.guard else ApprovalGuard(self.root, self.harness(), self.console)
        guard.refuse_agent()
        rows = await self.group.resolve(refs)
        self.approved, self.kept, self.refused = [], [], {}
        self.left_out = list(self.group.left_out)
        waiting: List[str] = []
        for row in rows:
            plan = TicketPlanFile(self.folder(row.id), console=self.console)
            if plan.exists() and plan.approved():
                self.kept.append(row.id)
                self.console.line(LineKind.INFORMATION, f"{row.id}: already approved, kept")
                continue
            found = self.problem(row.id)
            if found is None:
                waiting.append(row.id)
                continue
            self.refused[row.id] = found
            self.console.line(LineKind.REFUSED, f"{row.id}: {found}")
        if waiting:
            answer = self.console.read(self.QUESTION.format(tickets=", ".join(waiting)))
            if answer is not None and answer.strip().lower() in self.YES:
                for ticket_id in waiting:
                    folder = self.folder(ticket_id)
                    plan = TicketPlanFile(folder, console=self.console)
                    digest = plan.digest()
                    try:
                        record = await guard.approve(ApprovalKind.PLAN, ticket_id, "sha256:" + digest, folder)
                    except SEApprovalError as error:
                        self.logger.warning("The approval of %s is refused.", ticket_id)
                        self.refused[ticket_id] = error.cause
                        self.console.line(LineKind.REFUSED, f"{ticket_id}: {error.cause} {error.action}")
                        continue
                    plan.approve()
                    self.approved.append(ticket_id)
                    if record is None:
                        self.console.line(LineKind.DONE, f"{ticket_id}: plan approved")
                        continue
                    TicketProgressFile(folder).add_event(
                        f"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})"
                    )
                    self.console.line(LineKind.DONE, f"{ticket_id}: {guard.line(record)}")
            else:
                self.logger.debug("The person did not agree: nothing is approved.")
        self.logger.info("Approved %d plans, refused %d.", len(self.approved), len(self.refused))
        return ExitCode.FAILURE if self.refused else ExitCode.SUCCESS
