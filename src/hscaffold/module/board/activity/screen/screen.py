from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.person.person import ActivityPersonBlock
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine
from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.module.board.claim.idle.idle import IdleClaim


class ActivityScreenBuilder:
    """Group the claimed tickets of the board by person (UC-F9-07 flows 3 and 4, BR-F9-01, BR-F9-07).

    Attributes:
        DAY_S (ClassVar[int]): The seconds in a day.
        root (Path): The root of the project.
        idle_days (int): The days with no activity after which a claim is released, 0 for never.
        clock (Callable[[], datetime]): Gives the current time, in UTC.
        idle (IdleClaim): Gives the last activity of a claim.
        logger (Logger): Logger instance.

    Notes:
        - It is read-only: it reads nothing but the ``PROGRESS.md`` times, through ``IdleClaim``.
    """

    DAY_S: ClassVar[int] = 86400

    def __init__(
        self,
        root: Path,
        idle_days: int,
        clock: Optional[Callable[[], datetime]] = None,
        idle: Optional[IdleClaim] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the builder.

        Args:
            root (Path): The root of the project.
            idle_days (int): The days with no activity after which a claim is released, 0 for never.
            clock (Optional[Callable[[], datetime]]): Gives the current time in UTC. The system clock when omitted.
            idle (Optional[IdleClaim]): Gives the last activity of a claim. One for ``root`` when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.idle_days = idle_days
        self.clock: Callable[[], datetime] = clock if clock else partial(datetime.now, UTC)
        self.idle = idle if idle else IdleClaim(root, idle_days)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _idle_left_s(self, line: BoardTicketLine, claim: ClaimRecord, now: datetime) -> Optional[int]:
        """Count the time left before the idle release, when the screen shows it.

        Args:
            line (BoardTicketLine): The ticket on the board.
            claim (ClaimRecord): The claim of the ticket.
            now (datetime): The current time.

        Returns:
            Optional[int]: The seconds left, or ``None`` when claims never go idle, the ticket is in review or has a
                pull request, or less than half of the idle days have passed.
        """
        match line.state:
            case TicketState.IN_REVIEW:
                self.logger.debug("No idle time for %s, which is in review.", line.roadmap_id)
                return None
            case _:
                if self.idle_days <= 0 or line.link.pull_request is not None:
                    self.logger.debug("No idle time for %s, which the idle rule leaves alone.", line.roadmap_id)
                    return None
        limit_s = self.idle_days * self.DAY_S
        elapsed_s = int((now - self.idle.last_activity(claim)).total_seconds())
        if elapsed_s * 2 < limit_s:
            self.logger.debug("No idle time for %s, active recently enough.", line.roadmap_id)
            return None
        return max(0, limit_s - elapsed_s)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket(self, line: BoardTicketLine, claim: ClaimRecord) -> ActivityTicketLine:
        """Build the line of one claimed ticket.

        Args:
            line (BoardTicketLine): The ticket on the board.
            claim (ClaimRecord): The claim of the ticket.

        Returns:
            ActivityTicketLine: The ticket, with the age of the claim and the idle time left.
        """
        now = self.clock()
        entry = ActivityTicketLine(
            roadmap_id=line.roadmap_id,
            title=line.title,
            state=line.state,
            claim_age_s=max(0, int((now - claim.claimed_at).total_seconds())),
            idle_left_s=self._idle_left_s(line, claim, now),
            link=line.link,
        )
        self.logger.debug("Built the activity line of %s.", line.roadmap_id)
        return entry

    def people(
        self,
        team: TeamConfig,
        phases: Sequence[BoardPhaseBlock],
        claims: ClaimRegister,
        person: Optional[str] = None,
    ) -> Tuple[List[ActivityPersonBlock], List[ActivityUnknownLine]]:
        """Group the claimed tickets of the board by active person.

        Args:
            team (TeamConfig): The team of the project.
            phases (Sequence[BoardPhaseBlock]): The phases of the board, in order.
            claims (ClaimRegister): The claims.
            person (Optional[str]): The id of the only person to keep, everyone when omitted.

        Returns:
            Tuple[List[ActivityPersonBlock], List[ActivityUnknownLine]]: One block per active person, in the order of
                the team, then the tickets claimed by no active person, in board order. With ``person``, only the
                block of that id and no unknown line.
        """
        live = {claim.ticket: claim for claim in claims.claims if claim.release_reason is None}
        members = [member for member in team.people if member.active]
        held: Dict[str, List[ActivityTicketLine]] = {member.id: [] for member in members}
        unknown: List[ActivityUnknownLine] = []
        for line in (line for phase in phases for line in phase.tickets):
            claim = live.get(line.roadmap_id)
            if claim is None or line.state is TicketState.DONE:
                continue
            entry = self.ticket(line, claim)
            if claim.person in held:
                held[claim.person].append(entry)
            else:
                self.logger.debug("Claim of %s is held by no active person.", line.roadmap_id)
                unknown.append(ActivityUnknownLine(account=claim.person, ticket=entry))
        blocks = [
            ActivityPersonBlock(person_id=member.id, name=member.name, roles=member.roles, tickets=held[member.id])
            for member in members
        ]
        if person is not None:
            self.logger.debug("Keeping only the block of %s.", person)
            blocks = [block for block in blocks if block.person_id == person]
            unknown = []
        self.logger.info("Built %d person blocks and %d unknown lines.", len(blocks), len(unknown))
        return blocks, unknown
