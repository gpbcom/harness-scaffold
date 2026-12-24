from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.board.view.advice.limit.limit import BoardLimitGate
from hscaffold.module.board.view.state.done.done import BoardDoneTickets
from hscaffold.module.board.view.state.record.record import BoardRunRecord
from hscaffold.module.ticket.start.rule.rule import StartRule


class UnclaimedTickets:
    """The tickets nobody holds that the start rule lets start (UC-F9-07 flow 5, BR-F9-04).

    Attributes:
        root (Path): The main checkout.
        config (HarnessConfig): The configuration of the harness.
        rule (StartRule): The start rule.
        logger (Logger): The logger of the class.

    Notes:
        - **The screen only reads**: its own start rule drops the team condition, which may publish a record or
          comment on a card.
    """

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        rule: Optional[StartRule] = None,
        done: Optional[BoardDoneTickets] = None,
        record: Optional[BoardRunRecord] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the unclaimed tickets.

        Args:
            root (Path): The main checkout.
            config (HarnessConfig): The configuration of the harness.
            rule (Optional[StartRule]): The start rule, a read-only one built from the root and configuration
                when ``None``.
            done (Optional[BoardDoneTickets]): The done tickets of this run, for the rule built here.
            record (Optional[BoardRunRecord]): The run record of this run, for the rule built here.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.rule = (
            rule
            if rule
            else StartRule(
                root,
                config.model_copy(update={"team": None}),
                limit=BoardLimitGate(config.orchestrator),
                done=done if done else BoardDoneTickets(root, config.git.development_branch),
                record=record if record else BoardRunRecord(root),
            )
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _accepted(self, row: RoadmapTicketRow) -> bool:
        """Ask the start rule whether one ticket, judged alone, is accepted.

        Args:
            row (RoadmapTicketRow): The ticket.

        Returns:
            bool: ``True`` when it is ready or held only for its plan, ``False`` when it cannot be judged.
        """
        try:
            verdict = await self.rule.judge(row, [], set())
        except (SEException, OSError) as error:
            self.logger.warning("Cannot judge %s: %s", row.id, type(error).__name__)
            return False
        accepted = verdict.state == StartState.READY or verdict.reasons == [StartRule.PLAN_REASON.format(ticket=row.id)]
        self.logger.debug("The start rule accepts %s: %s.", row.id, accepted)
        return accepted

    ############################
    # Publicly Exposed Methods #
    ############################

    async def tickets(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]:
        """Give the Ready tickets with no assignee that the start rule accepts.

        Args:
            phases (Sequence[BoardPhaseBlock]): The phases of the board.
            rows (Mapping[str, RoadmapTicketRow]): The roadmap row of each ticket.

        Returns:
            List[str]: The roadmap ids, in board order.
        """
        found: List[str] = []
        for phase in phases:
            for ticket in phase.in_state(TicketState.READY):
                row = rows.get(ticket.roadmap_id)
                if ticket.assignee is not None:
                    self.logger.debug("%s is held, not judged.", ticket.roadmap_id)
                elif row is None:
                    self.logger.debug("No roadmap row for %s, not judged.", ticket.roadmap_id)
                elif await self._accepted(row):
                    found.append(ticket.roadmap_id)
        self.logger.info("%d unclaimed tickets may start.", len(found))
        return found
