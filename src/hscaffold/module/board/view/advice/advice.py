from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.board.view.advice.limit.limit import BoardLimitGate
from hscaffold.module.board.view.state.done.done import BoardDoneTickets
from hscaffold.module.board.view.state.record.record import BoardRunRecord
from hscaffold.module.ticket.start.rule.rule import StartRule


class BoardAdvice:
    """The advice lines under the board screen (UC-F6-03 flow 6, S-F6-01).

    Attributes:
        READY_LINE (ClassVar[str]): The line of the Ready tickets the start rule accepts.
        REVIEW_LINE (ClassVar[str]): The line of the tickets in review whose checks failed.
        MERGED_LINE (ClassVar[str]): The line of the merged tickets whose worktree is still there.
        LINES_MAX (ClassVar[int]): The highest number of lines.
        root (Path): The main checkout.
        config (HarnessConfig): The configuration of the harness.
        rule (StartRule): The start rule.
        logger (Logger): The logger of the class.

    Notes:
        - **The advice only reads** (UC-F6-03): its own start rule drops the team condition, which reads the
          project-management tool and may comment on a card.
    """

    READY_LINE: ClassVar[str] = (
        "Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}"
    )
    REVIEW_LINE: ClassVar[str] = "In review, checks failed: {tickets}"
    MERGED_LINE: ClassVar[str] = "Merged, worktree still there: {count}. Free them with: hscaffold board prune"
    LINES_MAX: ClassVar[int] = 3

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        rule: Optional[StartRule] = None,
        done: Optional[BoardDoneTickets] = None,
        record: Optional[BoardRunRecord] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the advice.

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

    def _review(self, phases: Sequence[BoardPhaseBlock]) -> Optional[str]:
        """Write the line of the tickets in review whose checks failed.

        Args:
            phases (Sequence[BoardPhaseBlock]): The phases of the board.

        Returns:
            Optional[str]: The line, ``None`` when there is no such ticket.
        """
        failed = [
            f"{ticket.roadmap_id}, PR #{ticket.link.pull_request}"
            for phase in phases
            for ticket in phase.in_state(TicketState.IN_REVIEW)
            if ticket.link.cell == PullRequestCell.FOUND and ticket.link.checks_failed > 0
        ]
        self.logger.debug("%d tickets in review have failed checks.", len(failed))
        return self.REVIEW_LINE.format(tickets="; ".join(failed)) if failed else None

    def _merged(self, phases: Sequence[BoardPhaseBlock]) -> Optional[str]:
        """Write the line of the merged tickets whose worktree is still there.

        Args:
            phases (Sequence[BoardPhaseBlock]): The phases of the board.

        Returns:
            Optional[str]: The line, ``None`` when there is no such ticket.
        """
        count = sum(
            1 for phase in phases for ticket in phase.in_state(TicketState.DONE) if ticket.link.worktree is not None
        )
        self.logger.debug("%d merged tickets still have their worktree.", count)
        return self.MERGED_LINE.format(count=count) if count else None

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

    async def _ready(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> Optional[str]:
        """Write the line of the Ready tickets the start rule accepts.

        Args:
            phases (Sequence[BoardPhaseBlock]): The phases of the board.
            rows (Mapping[str, RoadmapTicketRow]): The roadmap row of each ticket.

        Returns:
            Optional[str]: The line, ``None`` when no ticket is accepted.
        """
        accepted: List[str] = []
        for phase in phases:
            for ticket in phase.in_state(TicketState.READY):
                row = rows.get(ticket.roadmap_id)
                if row is None:
                    self.logger.debug("No roadmap row for %s, not judged.", ticket.roadmap_id)
                elif await self._accepted(row):
                    accepted.append(ticket.roadmap_id)
        self.logger.debug("%d Ready tickets are accepted.", len(accepted))
        if not accepted:
            return None
        pronoun = "it" if len(accepted) == 1 else "them"
        return self.READY_LINE.format(tickets=", ".join(accepted), pronoun=pronoun, first=accepted[0])

    ############################
    # Publicly Exposed Methods #
    ############################

    async def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]:
        """Give the advice lines: Ready tickets, failed reviews, then merged worktrees.

        Args:
            phases (Sequence[BoardPhaseBlock]): The phases of the board.
            rows (Mapping[str, RoadmapTicketRow]): The roadmap row of each ticket.

        Returns:
            List[str]: The lines that apply, at most ``LINES_MAX``.
        """
        candidates = [await self._ready(phases, rows), self._review(phases), self._merged(phases)]
        lines = [line for line in candidates if line is not None][: self.LINES_MAX]
        self.logger.info("The board has %d advice lines.", len(lines))
        return lines
