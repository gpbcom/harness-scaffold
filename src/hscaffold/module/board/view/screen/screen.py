from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.view.link.reading.reading import LinkReading
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.state.state import BoardStates
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine


class BoardScreenBuilder:
    """The builder of the phase blocks of the board shown in the terminal (BR-F6-05).

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder of the phase blocks.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(
        self,
        record: BoardRecord,
        states: BoardStates,
        links: LinkReading,
        claims: ClaimRegister,
    ) -> BoardTicketLine:
        """Build the line of one ticket.

        Args:
            record (BoardRecord): The board record of the ticket.
            states (BoardStates): The state of each ticket.
            links (LinkReading): The worktree and pull request of each ticket.
            claims (ClaimRegister): The claims of the tickets.

        Returns:
            BoardTicketLine: The line, with the person of the live claim and the prerequisites that are not done.
        """
        assignee = next(
            (
                claim.person
                for claim in claims.claims
                if claim.ticket == record.roadmap_id and claim.release_reason is None
            ),
            None,
        )
        state = states.state_of(record.roadmap_id)
        line = BoardTicketLine(
            roadmap_id=record.roadmap_id,
            title=record.title,
            state=TicketState.BACKLOG if state is None else state,
            assignee=assignee,
            blocked_by=[blocker for blocker in record.blocked_by if states.state_of(blocker) is not TicketState.DONE],
            link=links.link_of(record.roadmap_id),
        )
        self.logger.debug("Built the line of the ticket %s in the state %s.", line.roadmap_id, line.state.value)
        return line

    ############################
    # Publicly Exposed Methods #
    ############################

    def phases(
        self,
        records: Sequence[BoardRecord],
        states: BoardStates,
        links: LinkReading,
        claims: ClaimRegister,
        phase: Optional[str] = None,
    ) -> List[BoardPhaseBlock]:
        """Build one block per phase, with the lines of its tickets, in record order.

        Args:
            records (Sequence[BoardRecord]): The board records of the roadmap.
            states (BoardStates): The state of each ticket. A ticket without one is in the backlog.
            links (LinkReading): The worktree and pull request of each ticket.
            claims (ClaimRegister): The claims of the tickets.
            phase (Optional[str]): The id of the only phase to show, or ``None`` for every phase.

        Returns:
            List[BoardPhaseBlock]: The blocks, empty when no phase has the id asked for.
        """
        blocks = [
            BoardPhaseBlock(
                roadmap_id=header.roadmap_id,
                title=header.title,
                tickets=[
                    self._line(record, states, links, claims)
                    for record in records
                    if record.kind == BoardItemKind.TICKET and record.milestone == header.roadmap_id
                ],
            )
            for header in records
            if header.kind == BoardItemKind.PHASE and (phase is None or header.roadmap_id == phase)
        ]
        self.logger.info("Built %d phase blocks of the board.", len(blocks))
        return blocks
