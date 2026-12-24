from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class WaitingApprovals:
    """The plans and pushes waiting for an approval, with who may give it (UC-F9-07 flow 4, BR-F9-02, E-F9-04).

    Attributes:
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        PUSH_AWAITING (ClassVar[str]): The words of the push line of a push that waits.
        root (Path): The main checkout.
        team (TeamConfig): The team configuration.
        logger (Logger): The logger of the class.

    Notes:
        - **It only reads**: it writes nothing, approves nothing and reads nobody's identity (BR-F6-02).
    """

    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    PUSH_AWAITING: ClassVar[str] = "AWAITING CODE REVIEW"

    def __init__(self, root: Path, team: TeamConfig, logger: Optional[Logger] = None) -> None:
        """Create the reader of the waiting approvals.

        Args:
            root (Path): The main checkout.
            team (TeamConfig): The team configuration.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.team = team
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _waiting(self, ticket: str) -> Optional[ApprovalKind]:
        """Say which approval the plan of a ticket waits for.

        Args:
            ticket (str): The roadmap id of the ticket.

        Returns:
            Optional[ApprovalKind]: The plan or the push, ``None`` when nothing waits, when there is no plan file or
                when it cannot be read.
        """
        plan = TicketPlanFile(self.root / self.TICKETS_FOLDER / ticket)
        try:
            if not plan.exists():
                return None
            if not plan.approved():
                return ApprovalKind.PLAN
            waiting = ApprovalKind.PUSH if plan.push() == self.PUSH_AWAITING else None
        except (OSError, SEException) as error:
            self.logger.warning("Skipped a plan file: %s.", type(error).__name__)
            return None
        self.logger.debug("Read an approved plan file.")
        return waiting

    def _author(self, ticket: str, claims: ClaimRegister) -> Optional[str]:
        """Give the person of the live claim of a ticket.

        Args:
            ticket (str): The roadmap id of the ticket.
            claims (ClaimRegister): The claims.

        Returns:
            Optional[str]: The person id, ``None`` when no claim is live.
        """
        claim = claims.of(ticket)
        self.logger.debug("Looked up the claim of a waiting ticket.")
        return claim.person if claim and claim.release_reason is None else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def who(self, kind: ApprovalKind) -> Tuple[List[str], List[str]]:
        """Give who may approve one kind of step (BR-F9-02).

        Args:
            kind (ApprovalKind): The kind of approval.

        Returns:
            Tuple[List[str], List[str]]: The approving roles, in their order, and the ids of the active people holding
                one of them, in team order.
        """
        roles = [role for step in self.team.approvers.by_kind() if step.kind == kind.value for role in step.roles]
        people = [person.id for person in self.team.people if person.active and set(person.roles) & set(roles)]
        self.logger.debug("%d people may approve a %s.", len(people), kind.value)
        return roles, people

    def lines(self, tickets: Sequence[BoardTicketLine], claims: ClaimRegister) -> List[ActivityApprovalLine]:
        """List the plans and pushes waiting for an approval, in the order of the tickets.

        Args:
            tickets (Sequence[BoardTicketLine]): The tickets, a done one being passed over.
            claims (ClaimRegister): The claims, which give the author.

        Returns:
            List[ActivityApprovalLine]: One line per waiting plan or push.
        """
        found: List[ActivityApprovalLine] = []
        for ticket in tickets:
            if ticket.state == TicketState.DONE:
                continue
            kind = self._waiting(ticket.roadmap_id)
            if kind is None:
                continue
            roles, people = self.who(kind)
            found.append(
                ActivityApprovalLine(
                    kind=kind,
                    ticket=ticket.roadmap_id,
                    author=self._author(ticket.roadmap_id, claims),
                    roles=roles,
                    people=people,
                )
            )
        self.logger.info("%d approvals are waiting.", len(found))
        return found
