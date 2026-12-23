from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.exception import SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile


class PlanApprovalGate(TicketFlow):
    """The gate that ``hscaffold ticket run`` meets first: nothing is built before a person approves the plan.

    Attributes:
        APPROVED_EVENT (ClassVar[str]): The start of the event recorded when an approved plan passes.
        DIGEST_MARK (ClassVar[str]): The text before the fingerprint of the approved graph, in that event.
        VOID_EVENT (ClassVar[str]): The event recorded when an approval is void.
        guard (Optional[ApprovalGuard]): The guard that checks the people named for plans, built when ``None``.
        logger (Logger): The logger of the gate.

    Notes:
        - **The gate never writes the approval**: only a person does.
        - It writes the status line in one case, back to awaiting approval, for a plan that changed after its view.
        - Without a team, the approval event holds its time, the fingerprint of the approved task graph and no name.
        - With a team, the approved line passes only for a person named in ``team.approvers.plan``, and the event
          also holds that person, their role and the time they approved.
        - Each check compares that fingerprint with the graph now: an edit after approval voids it, even when the
          json block and the view were edited together.
    """

    APPROVED_EVENT: ClassVar[str] = "Plan approved"
    DIGEST_MARK: ClassVar[str] = " (graph "
    VOID_EVENT: ClassVar[str] = "Approval void: the plan changed after its view was written"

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

    def _is_gate_event(self, event: str) -> bool:
        """Say whether an event is one of the two the gate records.

        Args:
            event (str): The text of an event.

        Returns:
            bool: ``True`` for the approval event and the void event.
        """
        return event.startswith(self.APPROVED_EVENT) or event.startswith(self.VOID_EVENT)

    def _approved_digest(self, event: str) -> str:
        """Read the fingerprint of an approval event.

        Args:
            event (str): The text of an approval event.

        Returns:
            str: The fingerprint, or an empty text when the event holds none.
        """
        return event.partition(self.DIGEST_MARK)[2].rstrip(")")

    def _void(self, identifier: str, plan: TicketPlanFile, progress: TicketProgressFile) -> SETicketPlanStale:
        """Void the approval and build the refusal.

        Args:
            identifier (str): The ID of the ticket.
            plan (TicketPlanFile): The plan.
            progress (TicketProgressFile): The progress file.

        Returns:
            SETicketPlanStale: The error to raise.
        """
        plan.void()
        progress.add_event(self.VOID_EVENT)
        self.logger.info("Voided the approval of %s.", identifier)
        return SETicketPlanStale(
            f"The plan of {identifier} changed after its view was written or approved, so its approval is void.",
            f"Render the plan again, read it, then write {plan.approved_line()} on its first line.",
        )

    async def _author(self, ticket_id: str, config: HarnessConfig, digest: str) -> str:
        """Find the start of the event that records an approval, checking the person who gave it with a team.

        Args:
            ticket_id (str): The ID of the ticket.
            config (HarnessConfig): The configuration of the project.
            digest (str): The fingerprint of the task graph approved.

        Returns:
            str: The event, without the fingerprint.

        Raises:
            SEApprovalByAgent: When an agent asks.
            SEApprovalCredentialMissing: When the host credential is missing or refused.
            SEApprovalNotInTeam: When the identity is no active person.
            SEApprovalNotNamed: When the person holds none of the roles that approve a plan.
            SEApprovalUnreadable: When ``approvals.json`` cannot be read.
            SEApprovalUnwritable: When ``approvals.json`` cannot be written.
        """
        guard = self.guard or ApprovalGuard(self.root, config, self.console)
        if not guard.active():
            self.logger.debug("The project has no team, the approval of %s is not attributed.", ticket_id)
            return self.APPROVED_EVENT
        subject_hash = "sha256:" + digest
        folder = self.folder(ticket_id)
        record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)
        if record is None:
            record = await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)
        if record is None:
            self.logger.debug("The guard recorded nothing for %s.", ticket_id)
            return self.APPROVED_EVENT
        return guard.event(record)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def check(self, ticket_id: str) -> None:
        """Pass for an approved and current plan, and record its approval once.

        Args:
            ticket_id (str): The ID of the ticket.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanNotApproved: When the person has not approved the plan.
            SETicketPlanStale: When the plan changed after its view, once its approval is void.
            SETicketPlanUnreadable: When the plan cannot be read.
            SEApprovalByAgent: When an agent asks, with a team.
            SEApprovalCredentialMissing: When the host credential is missing or refused.
            SEApprovalNotInTeam: When the identity is no active person.
            SEApprovalNotNamed: When the person holds none of the roles that approve a plan.
            SEApprovalUnreadable: When ``approvals.json`` cannot be read.
            SEApprovalUnwritable: When ``approvals.json`` cannot be written.
        """
        identifier = self.ticket_id(ticket_id)
        config = self.harness()
        folder = self.folder(identifier)
        plan = TicketPlanFile(folder)
        if not plan.exists():
            self.logger.error("The ticket %s has no plan.", identifier)
            raise SETicketPlanMissing(
                f"The ticket {identifier} has no plan.",
                f"Plan the ticket first: {self.relative(plan.path)} is missing.",
            )
        if not plan.approved():
            self.logger.error("The plan of %s is not approved.", identifier)
            raise SETicketPlanNotApproved(
                f"The plan of {identifier} is not approved.",
                f"Read {self.relative(plan.path)}, then write {plan.approved_line()} on its first line.",
            )
        progress = TicketProgressFile(folder)
        if not plan.current():
            self.logger.error("The plan of %s changed after its view was written.", identifier)
            raise self._void(identifier, plan, progress)
        digest = plan.digest()
        latest = [event for event in progress.events() if self._is_gate_event(event)]
        if latest and latest[-1].startswith(self.APPROVED_EVENT):
            if self._approved_digest(latest[-1]) != digest:
                self.logger.error("The plan of %s changed after its approval.", identifier)
                raise self._void(identifier, plan, progress)
            self.logger.debug("The approval of %s is already recorded.", identifier)
            return
        event = await self._author(identifier, config, digest)
        progress.add_event(f"{event}{self.DIGEST_MARK}{digest})")
        self.logger.info("Recorded the approval of %s.", identifier)
