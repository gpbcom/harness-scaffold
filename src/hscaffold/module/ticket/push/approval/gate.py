from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.exception import SETicketPlanMissing
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting, SETicketPushRefused


class PushApprovalGate(TicketFlow):
    """The gate on the push line of a plan: nothing is pushed before a person reviews the code (BR-F5-07).

    Attributes:
        AGENT_VARIABLE (ClassVar[str]): The variable set, not empty, in a process started for an agent.
        EVENT_PREFIX (ClassVar[str]): The start of every event the gate records.
        AWAITING_EVENT (ClassVar[str]): The event recorded when the run ends awaiting the code review.
        APPROVED_EVENT (ClassVar[str]): The event recorded when a person's approval passes.
        EARLY_EVENT (ClassVar[str]): The event recorded when an approval was written too early.
        REFUSED_EVENT (ClassVar[str]): The event recorded when an agent wrote an approval.
        NEXT_STEP (ClassVar[str]): The line printed when the run ends awaiting the code review.
        guard (Optional[ApprovalGuard]): The guard that checks the people named for pushes, built when ``None``.
        logger (Logger): The logger of the gate.

    Notes:
        - **The gate never writes the approval**: only a person does.
        - With a team, the approved line passes only for a person named in ``team.approvers.push``, and the event
          recorded names its author, their role and the time.
        - Nothing here commits, stages or pushes.
    """

    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    EVENT_PREFIX: ClassVar[str] = "Push "
    AWAITING_EVENT: ClassVar[str] = "Push awaiting code review"
    APPROVED_EVENT: ClassVar[str] = "Push approved"
    EARLY_EVENT: ClassVar[str] = "Push approval void: written before every task was integrated"
    REFUSED_EVENT: ClassVar[str] = "Push approval refused: written by an agent"
    NEXT_STEP: ClassVar[str] = (
        "Review the code of {ticket}, then write {line} under the plan line of {path} "
        "and run: hscaffold ticket run {ticket}"
    )

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        guard: Optional[ApprovalGuard] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            guard (Optional[ApprovalGuard]): The approval guard to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.guard = guard
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _by_agent(self) -> bool:
        """Tell whether the process was started for an agent.

        Returns:
            bool: ``True`` when ``AGENT_VARIABLE`` is set and not empty.
        """
        return bool(self.console.probe.environment.get(self.AGENT_VARIABLE))

    def _plan(self, ticket_id: str) -> TicketPlanFile:
        """Find the plan of a ticket.

        Args:
            ticket_id (str): The ID of the ticket, already checked.

        Returns:
            TicketPlanFile: The plan, which exists.

        Raises:
            SETicketPlanMissing: When the ticket has no plan.
        """
        plan = TicketPlanFile(self.folder(ticket_id))
        if not plan.exists():
            self.logger.error("The ticket %s has no plan.", ticket_id)
            raise SETicketPlanMissing(
                f"The ticket {ticket_id} has no plan.",
                f"Plan the ticket first: {self.relative(plan.path)} is missing.",
            )
        return plan

    def _last_event(self, progress: TicketProgressFile) -> str:
        """Read the last push event.

        Args:
            progress (TicketProgressFile): The progress file.

        Returns:
            str: The text of the last event of the gate, or an empty text when there is none.
        """
        pushes = [event for event in progress.events() if event.startswith(self.EVENT_PREFIX)]
        self.logger.debug("Found %d push events.", len(pushes))
        return pushes[-1] if pushes else ""

    def _refuse(self, ticket_id: str, progress: TicketProgressFile) -> None:
        """Record that an agent wrote an approval.

        Args:
            ticket_id (str): The ID of the ticket.
            progress (TicketProgressFile): The progress file.
        """
        self.logger.error("An agent wrote the approval of the push of %s.", ticket_id)
        progress.add_event(self.REFUSED_EVENT)

    async def _author(self, ticket_id: str, plan: TicketPlanFile) -> str:
        """Find the event that records an approval, checking the person who gave it with a team.

        Args:
            ticket_id (str): The ID of the ticket.
            plan (TicketPlanFile): The plan of the ticket.

        Returns:
            str: The event to record.

        Raises:
            SEApprovalError: When the author is not a person named for pushes.
        """
        guard = self.guard or ApprovalGuard(self.root, self.harness(), self.console)
        if not guard.active():
            self.logger.debug("The project has no team, the approval of %s is not attributed.", ticket_id)
            return self.APPROVED_EVENT
        subject_hash = "sha256:" + plan.digest()
        folder = self.folder(ticket_id)
        record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)
        if record is None:
            record = await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)
        if record is None:
            return self.APPROVED_EVENT
        return guard.event(record)

    ############################
    # Publicly Exposed Methods #
    ############################

    def await_review(self, ticket_id: str) -> None:
        """End a run awaiting the code review: write the push line, record it and print the next step.

        Args:
            ticket_id (str): The ID of the ticket.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketPlanMissing: When the ticket has no plan.
        """
        identifier = self.ticket_id(ticket_id)
        plan = self._plan(identifier)
        progress = TicketProgressFile(self.folder(identifier))
        if plan.push() == "APPROVED":
            self._refuse(identifier, progress)
        plan.write_push(plan.push_awaiting_line())
        progress.add_event(self.AWAITING_EVENT)
        self.console.text(
            self.NEXT_STEP.format(ticket=identifier, line=plan.push_approved_line(), path=self.relative(plan.path))
        )
        self.logger.info("The push of %s awaits its code review.", identifier)

    async def check(self, ticket_id: str, complete: bool) -> bool:
        """Say whether a person approved the push of a ticket.

        Args:
            ticket_id (str): The ID of the ticket.
            complete (bool): Whether every task of the plan is integrated.

        Returns:
            bool: ``True`` for a person's approval of a complete ticket, ``False`` otherwise.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPushAwaiting: When the ticket is complete and its push line is not approved.
            SETicketPushRefused: When an agent wrote the approval.
            SEApprovalError: When the author of the approval is not a person named for pushes.
        """
        identifier = self.ticket_id(ticket_id)
        plan = self._plan(identifier)
        state = plan.push()
        if state == "-":
            self.logger.debug("The plan of %s has no push line.", identifier)
            return False
        progress = TicketProgressFile(self.folder(identifier))
        if state != "APPROVED":
            if not complete:
                self.logger.debug("The push of %s awaits its tasks.", identifier)
                return False
            self.logger.error("The push of %s awaits the code review.", identifier)
            raise SETicketPushAwaiting(
                f"The push of {identifier} awaits its code review: "
                f"{plan.push_awaiting_line()} is written in {plan.path}.",
                f"Review the code, then write {plan.push_approved_line()} under the plan line.",
            )
        if self._by_agent():
            self._refuse(identifier, progress)
            self.logger.error("The approval of the push of %s is refused.", identifier)
            raise SETicketPushRefused(
                f"The approval of the push of {identifier} was written by an agent.",
                "Review the code yourself, then write the approval from your own terminal.",
            )
        if not complete:
            plan.write_push(plan.push_awaiting_line())
            progress.add_event(self.EARLY_EVENT)
            self.logger.warning("The approval of %s was written before every task was integrated.", identifier)
            return False
        if self._last_event(progress).startswith(self.APPROVED_EVENT):
            return True
        event = await self._author(identifier, plan)
        progress.add_event(event)
        self.logger.info("Recorded the approval of the push of %s.", identifier)
        return True
