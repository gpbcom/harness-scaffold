from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord


class StartRule:
    """The start rule of one ticket (BR-F5-08, D52, BR-F5-09).

    Attributes:
        PLAN_REASON (ClassVar[str]): The reason of a plan that is missing or not approved.
        STARTED_REASON (ClassVar[str]): The reason of a run that has started before.
        PREREQUISITE_REASON (ClassVar[str]): The reason of a prerequisite that is not done.
        UNMERGED_REASON (ClassVar[str]): The reason of a finished, unmerged prerequisite sharing a mergeable file.
        FILE_REASON (ClassVar[str]): The reason of a file held by another ticket.
        LIMIT_REASON (ClassVar[str]): The reason of a machine over its limits.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        root (Path): The main checkout.
        config (HarnessConfig): The configuration of the harness.
        limit (LimitGate): The gate of the machine limits.
        done (DoneTickets): The reader of the done tickets.
        mergeable (MergeableFileSet): The mergeable files of the configured packs.
        record (TicketRunRecord): The record of the runs.
        assignee (Optional[StartAssignee]): The assignee condition, no condition when ``None``.
        logger (Logger): The logger of the class.
    """

    PLAN_REASON: ClassVar[str] = "The plan of {ticket} is not approved."
    STARTED_REASON: ClassVar[str] = (
        "The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}."
    )
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} is not done."
    UNMERGED_REASON: ClassVar[str] = "Prerequisite {ticket} is finished but not merged, and shares {file}."
    FILE_REASON: ClassVar[str] = "{file} is held by {ticket}."
    LIMIT_REASON: ClassVar[str] = "The machine is over its limits."
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        limit: Optional[LimitGate] = None,
        done: Optional[DoneTickets] = None,
        mergeable: Optional[MergeableFileSet] = None,
        record: Optional[TicketRunRecord] = None,
        assignee: Optional[StartAssignee] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the rule.

        Args:
            root (Path): The main checkout.
            config (HarnessConfig): The configuration of the harness.
            limit (Optional[LimitGate]): The limit gate, built from the configuration when ``None``.
            done (Optional[DoneTickets]): The done tickets reader, a new one when ``None``.
            mergeable (Optional[MergeableFileSet]): The mergeable files, those of the packs when ``None``.
            record (Optional[TicketRunRecord]): The run record, a new one when ``None``.
            assignee (Optional[StartAssignee]): The assignee condition, no condition when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.limit = limit if limit else LimitGate(MachineMeter(), config.orchestrator)
        self.done = done if done else DoneTickets(root, config.git.development_branch)
        self.mergeable = mergeable if mergeable else MergeableFileSet(PackSet().packs(config))
        self.record = record if record else TicketRunRecord(root)
        self.assignee = assignee
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, ticket_id: str) -> List[str]:
        """Read the files of the plan of one ticket.

        Args:
            ticket_id (str): The ticket.

        Returns:
            List[str]: The sorted files, empty when the plan is missing or unreadable.
        """
        plan = TicketPlanFile(self.root / self.TICKETS_FOLDER / ticket_id)
        if not plan.exists():
            self.logger.debug("No plan for %s.", ticket_id)
            return []
        try:
            tasks = plan.tasks()
        except SETicketPlanUnreadable as error:
            self.logger.warning("Skipping the unreadable plan of %s: %s", ticket_id, type(error).__name__)
            return []
        return sorted({path for task in tasks for path in task.files})

    def _unmerged(self, own: Sequence[str], finished: Set[str], merged: Set[str], row: RoadmapTicketRow) -> List[str]:
        """Give the reasons of the finished but unmerged prerequisites sharing a mergeable file.

        Args:
            own (Sequence[str]): The files of the ticket's plan.
            finished (Set[str]): The finished tickets.
            merged (Set[str]): The merged tickets.
            row (RoadmapTicketRow): The ticket judged.

        Returns:
            List[str]: One reason per prerequisite, sorted.
        """
        reasons: List[str] = []
        for prerequisite in sorted(row.prerequisites):
            if prerequisite not in finished or prerequisite in merged:
                continue
            pairs = self.shared(own, self._files(prerequisite))
            common = [
                path
                for path, other in pairs
                if self.mergeable.is_mergeable(path) and self.mergeable.is_mergeable(other)
            ]
            if common:
                self.logger.debug("Prerequisite %s is unmerged and shares %s.", prerequisite, common[0])
                reasons.append(self.UNMERGED_REASON.format(ticket=prerequisite, file=common[0]))
        return reasons

    def _locks(self, own: Sequence[str], holders: Sequence[Tuple[str, List[str]]]) -> Tuple[List[str], bool]:
        """Judge the files shared with the kept holders.

        Args:
            own (Sequence[str]): The files of the ticket's plan.
            holders (Sequence[Tuple[str, List[str]]]): Each kept holder with its files.

        Returns:
            Tuple[List[str], bool]: The reasons of the files held, and whether a holder shares mergeable files only.
        """
        reasons: List[str] = []
        mergeable_only = False
        for holder, files in holders:
            pairs = self.shared(own, files)
            blocking = sorted(
                {
                    path
                    for path, other in pairs
                    if not (self.mergeable.is_mergeable(path) and self.mergeable.is_mergeable(other))
                }
            )
            reasons.extend(self.FILE_REASON.format(file=path, ticket=holder) for path in blocking)
            if pairs and not blocking:
                mergeable_only = True
            self.logger.debug("Holder %s shares %d pairs, %d of them blocking.", holder, len(pairs), len(blocking))
        return reasons, mergeable_only

    async def _kept(
        self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]
    ) -> List[Tuple[str, List[str]]]:
        """Keep the open tickets that hold their files against the ticket.

        Args:
            row (RoadmapTicketRow): The ticket judged.
            group (Sequence[str]): The IDs of the tickets of the group.
            running (Set[str]): The group tickets started by this process.

        Returns:
            List[Tuple[str, List[str]]]: Each kept holder with its files, sorted by ticket.
        """
        facts = PlannerFacts(self.root, self.root / self.TICKETS_FOLDER)
        kept: List[Tuple[str, List[str]]] = []
        for holder, files in facts.held(row.id).items():
            if holder not in group or holder in running or await self.record.started(holder):
                kept.append((holder, files))
            else:
                self.logger.debug("Holder %s is a group ticket not started, left out.", holder)
        return kept

    ############################
    # Publicly Exposed Methods #
    ############################

    def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]:
        """Pair the paths that overlap.

        Args:
            own (Sequence[str]): The paths of the ticket.
            held (Sequence[str]): The paths of another ticket.

        Returns:
            List[Tuple[str, str]]: Each overlapping (own, held) pair, sorted, once.

        Notes:
            - Two paths overlap when they are equal, or when one ends with ``/`` and the other starts with it.
        """
        pairs: Set[Tuple[str, str]] = set()
        for path in own:
            for other in held:
                if (
                    path == other
                    or (other.endswith("/") and path.startswith(other))
                    or (path.endswith("/") and other.startswith(path))
                ):
                    pairs.add((path, other))
        self.logger.debug("Found %d overlapping pairs.", len(pairs))
        return sorted(pairs)

    def unforceable(self, verdict: StartVerdict) -> List[str]:
        """Give the reasons of one verdict that ``--force`` never skips.

        Args:
            verdict (StartVerdict): The verdict of a ticket.

        Returns:
            List[str]: The reasons of the assignee condition, in order, empty without an assignee condition.
        """
        if self.assignee is None:
            self.logger.debug("No assignee condition, every reason of %s can be forced.", verdict.ticket)
            return []
        reasons = [reason for reason in verdict.reasons if self.assignee.is_reason(reason)]
        self.logger.debug("%d reasons of %s are never forced.", len(reasons), verdict.ticket)
        return reasons

    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict:
        """Judge whether one ticket may start.

        Args:
            row (RoadmapTicketRow): The ticket judged.
            group (Sequence[str]): The IDs of the tickets of the group.
            running (Set[str]): The group tickets started by this process, the ticket excluded.

        Returns:
            StartVerdict: Done, in review, held with its reasons, or ready with its place.
        """
        merged = await self.done.merged()
        finished = self.done.finished()
        done = merged | finished
        if row.id in done:
            self.logger.info("The ticket %s is done.", row.id)
            return StartVerdict(ticket=row.id, state=StartState.DONE)
        if await self.record.complete(row.id):
            self.logger.info("The ticket %s is complete and awaits its review.", row.id)
            return StartVerdict(ticket=row.id, state=StartState.REVIEW)
        plan = TicketPlanFile(self.root / self.TICKETS_FOLDER / row.id)
        reasons: List[str] = []
        place = StartPlace.CHECKOUT
        if not plan.exists() or not plan.approved():
            self.logger.debug("The plan of %s is missing or not approved.", row.id)
            reasons.append(self.PLAN_REASON.format(ticket=row.id))
        else:
            own = self._files(row.id)
            if await self.record.started(row.id) and row.id not in running:
                reasons.append(self.STARTED_REASON.format(ticket=row.id))
            reasons.extend(
                self.PREREQUISITE_REASON.format(ticket=name) for name in sorted(row.prerequisites) if name not in done
            )
            reasons.extend(self._unmerged(own, finished, merged, row))
            locks, mergeable_only = self._locks(own, await self._kept(row, group, running))
            reasons.extend(locks)
            if mergeable_only:
                place = StartPlace.WORKTREE
            if self.limit.over_machine_limit():
                reasons.append(self.LIMIT_REASON)
        unassigned = self.assignee.reason(row.id) if self.assignee is not None else None
        if unassigned is not None:
            reasons.append(unassigned)
        if reasons:
            self.logger.info("The ticket %s is held by %d reasons.", row.id, len(reasons))
            return StartVerdict(ticket=row.id, state=StartState.HELD, reasons=reasons)
        self.logger.info("The ticket %s is ready, in %s.", row.id, place.value)
        return StartVerdict(ticket=row.id, state=StartState.READY, place=place)
