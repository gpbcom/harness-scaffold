from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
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
        NOT_BUILT (ClassVar[str]): The sentence shown while running a plan is not built.
        logger (Logger): The logger of the gate.

    Notes:
        - **The gate never writes the approval**: only a person does.
        - It writes the status line in one case, back to awaiting approval, for a plan that changed after its view.
        - The approval event holds its time, the fingerprint of the approved task graph and no name.
        - Each check compares that fingerprint with the graph now: an edit after approval voids it, even when the
          json block and the view were edited together.
    """

    APPROVED_EVENT: ClassVar[str] = "Plan approved"
    DIGEST_MARK: ClassVar[str] = " (graph "
    VOID_EVENT: ClassVar[str] = "Approval void: the plan changed after its view was written"
    NOT_BUILT: ClassVar[str] = (
        "The plan of {ticket} is approved, but running a plan is not available yet: nothing was built."
    )

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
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
            f"Render the plan again, read it, then write {TicketPlanFile.APPROVED} on its first line.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, ticket_id: str) -> None:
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
        """
        identifier = self.ticket_id(ticket_id)
        self.harness()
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
                f"Read {self.relative(plan.path)}, then write {TicketPlanFile.APPROVED} on its first line.",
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
        progress.add_event(f"{self.APPROVED_EVENT}{self.DIGEST_MARK}{digest})")
        self.logger.info("Recorded the approval of %s.", identifier)

    def answer(self, ticket_id: str) -> ExitCode:
        """Check the gate, then say that running a plan is not built yet.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            ExitCode: ``ExitCode.FAILURE``, as nothing was built.

        Raises:
            SETicketError: As ``check`` does.
        """
        identifier = self.ticket_id(ticket_id)
        self.check(identifier)
        self.console.line(LineKind.INFORMATION, self.NOT_BUILT.format(ticket=identifier))
        self.logger.info("Built nothing for %s.", identifier)
        return ExitCode.FAILURE
