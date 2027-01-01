from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate


class TicketGates(TicketFlow):
    """The person's gates of one ticket, as a fix round meets them (UC-F6-09, BR-F5-01, BR-F5-07).

    Attributes:
        AWAITING_STATE (ClassVar[str]): What ``TicketPlanFile.push`` reads while the push awaits the code review.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the gates.

    Notes:
        - **No agent gives an approval here**: the plan is approved only once a person typed it, and the push line is
          only ever read, or set to await the code review.
    """

    AWAITING_STATE: ClassVar[str] = "AWAITING CODE REVIEW"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gates.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def plan_approved(self, ticket_id: str) -> bool:
        """Say whether the plan of a ticket is approved.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            bool: ``True`` when the status line of its plan is the approved one.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
        """
        return TicketPlanFile(self.folder(self.ticket_id(ticket_id))).approved()

    def await_review(self, ticket_id: str) -> None:
        """Write that the push awaits the code review, unless the push line already says so.

        Args:
            ticket_id (str): The ID of the ticket.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketPlanMissing: When the ticket has no plan.
        """
        identifier = self.ticket_id(ticket_id)
        plan = TicketPlanFile(self.folder(identifier))
        if plan.exists() and plan.push() == self.AWAITING_STATE:
            self.logger.debug("The push of %s already awaits its code review.", identifier)
            return
        PushApprovalGate(self.root, self.console).await_review(identifier)
        self.logger.info("Left the push of %s to the code review.", identifier)

    async def approve_plan(self, ticket_id: str) -> None:
        """Record the approval of the plan that the person typed, as ``hscaffold ticket approve`` does.

        Args:
            ticket_id (str): The ID of the ticket.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketPlanStale: When the plan changed after its view, or the personal variant changed.
            SETicketPlanUnreadable: When the plan is missing or cannot be read.
            SEApprovalError: When an agent asks, or the person is not named to approve a plan.
        """
        identifier = self.ticket_id(ticket_id)
        guard = ApprovalGuard(self.root, self.harness(), self.console)
        guard.refuse_agent()
        folder = self.folder(identifier)
        plan = TicketPlanFile(folder, console=self.console)
        if not plan.approved():
            await guard.approve(ApprovalKind.PLAN, identifier, "sha256:" + plan.digest(), folder)
            plan.approve()
        await PlanApprovalGate(self.root, self.console, guard).check(identifier)
        self.logger.info("The plan of %s is approved.", identifier)

    async def push_approved(self, ticket_id: str) -> bool:
        """Say whether a person approved the push of a ticket whose tasks are all integrated.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            bool: ``True`` for a person's approval, ``False`` with no push line or while it awaits the code review.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPushRefused: When an agent wrote the approval.
            SEApprovalError: When the author of the approval is not a person named for pushes.
        """
        try:
            return await PushApprovalGate(self.root, self.console).check(ticket_id, True)
        except SETicketPushAwaiting:
            self.logger.debug("The push still awaits its code review.")
            return False
