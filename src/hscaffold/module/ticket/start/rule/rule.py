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
from hscaffold.module.ticket.group.checkout.checkout import TicketCheckout
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.area.area import StartArea
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.checkout.checkout import StartCheckout
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet
from hscaffold.module.ticket.start.rule.phase.phase import StartPhaseGate
from hscaffold.module.ticket.start.rule.queue.queue import StartQueueLog
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord
from hscaffold.module.ticket.start.rule.team.team import StartTeam


class StartRule:
    """The start rule of one ticket (BR-F5-08, BR-F5-16, BR-F5-17, D52, D63, BR-F5-09, BR-F9-04).

    Attributes:
        PLAN_REASON (ClassVar[str]): The reason of a plan that is missing or not approved.
        STARTED_REASON (ClassVar[str]): The reason of a run that has started before.
        PREREQUISITE_REASON (ClassVar[str]): The reason of a prerequisite that is not done.
        UNMERGED_REASON (ClassVar[str]): The reason of a finished, unmerged prerequisite sharing a mergeable file.
        FILE_REASON (ClassVar[str]): The reason of a file held by another ticket.
        LIMIT_REASON (ClassVar[str]): The reason of a machine over its limits.
        BEHIND_REASON (ClassVar[str]): The reason of a checkout that lacks the merge of a prerequisite.
        FORCED_EVENT (ClassVar[str]): The event of a forced start, one per reason skipped.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        root (Path): The main checkout.
        config (HarnessConfig): The configuration of the harness.
        limit (LimitGate): The gate of the machine limits.
        done (DoneTickets): The reader of the done tickets.
        mergeable (MergeableFileSet): The mergeable files of the configured packs.
        record (TicketRunRecord): The record of the runs.
        assignee (Optional[StartAssignee]): The assignee condition, no condition when ``None``.
        team (Optional[StartTeam]): The team condition, no condition when ``None``.
        areas (StartArea): The areas the tickets lock.
        checkout (StartCheckout): The check of the merged prerequisites a checkout holds.
        phase (StartPhaseGate): The gate on the efficiency report of the phase before.
        notes (List[str]): The notes of the team condition from the last judgement.
        queue (StartQueueLog): The record of the refusals and of the build run starts.
        logger (Logger): The logger of the class.

    Notes:
        - The team condition holds a ticket against every person's open tickets and pull requests, and an allowed
          start publishes its areas and plan files. It exists when the configuration has a team section or a team
          condition is given.
    """

    PLAN_REASON: ClassVar[str] = "The plan of {ticket} is not approved."
    STARTED_REASON: ClassVar[str] = (
        "The run of {ticket} has started before: resume it with hscaffold ticket run {ticket}."
    )
    PREREQUISITE_REASON: ClassVar[str] = "Prerequisite {ticket} is not done."
    UNMERGED_REASON: ClassVar[str] = "Prerequisite {ticket} is finished but not merged, and shares {file}."
    FILE_REASON: ClassVar[str] = "{file} is held by {ticket}."
    LIMIT_REASON: ClassVar[str] = "The machine is over its limits."
    BEHIND_REASON: ClassVar[str] = (
        "The checkout lacks the merge of prerequisite {ticket}. "  # noqa: E501
        "Bring it up to date with hscaffold board prune --rebase-live."
    )
    FORCED_EVENT: ClassVar[str] = "Started with --force past: {reason}"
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
        team: Optional[StartTeam] = None,
        areas: Optional[StartArea] = None,
        checkout: Optional[StartCheckout] = None,
        phase: Optional[StartPhaseGate] = None,
        queue: Optional[StartQueueLog] = None,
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
            team (Optional[StartTeam]): The team condition, when ``None`` one built from a configuration with a
                team section, and no condition otherwise.
            areas (Optional[StartArea]): The areas of the tickets, those of the roadmap of ``root`` when ``None``.
            checkout (Optional[StartCheckout]): The checkout check, one on the development branch when ``None``.
            phase (Optional[StartPhaseGate]): The phase gate, when ``None`` one that requires the report unless the
                configuration's rules say otherwise.
            queue (Optional[StartQueueLog]): The record of the queue, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.limit = limit if limit else LimitGate(MachineMeter(), config.orchestrator)
        self.done = done if done else DoneTickets(root, config.git.development_branch)
        self.mergeable = mergeable if mergeable else MergeableFileSet(PackSet().packs(config))
        self.record = record if record else TicketRunRecord(root)
        self.assignee = assignee
        self.team = team if team or config.team is None else StartTeam(root, config)
        self.areas = areas if areas else StartArea(root)
        self.checkout = checkout if checkout else StartCheckout(root, config.git.development_branch)
        required = config.rules.requires_efficiency_report if config.rules else True
        self.phase = phase if phase else StartPhaseGate(root, required)
        self.notes: List[str] = []
        self.queue = queue if queue else StartQueueLog(root)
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

    def _prerequisite(self, ticket_id: str) -> str:
        """Give the reason of one prerequisite that is not done, naming its person when the team knows one.

        Args:
            ticket_id (str): The prerequisite.

        Returns:
            str: The reason.
        """
        person = self.team.owner(ticket_id) if self.team is not None else None
        if person is None:
            self.logger.debug("The prerequisite %s is not done, and no other person holds it.", ticket_id)
            return self.PREREQUISITE_REASON.format(ticket=ticket_id)
        self.logger.debug("The prerequisite %s is not done, and another person holds it.", ticket_id)
        return StartTeam.PREREQUISITE_REASON.format(ticket=ticket_id, person=person)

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
            own (Sequence[str]): The paths of the ticket.
            holders (Sequence[Tuple[str, List[str]]]): Each kept holder with its paths.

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
        for item in facts.held(row.id):
            holder = item.ticket
            if holder not in group or holder in running or await self.record.started(holder):
                kept.append((holder, item.files))
            else:
                self.logger.debug("Holder %s is a group ticket not started, left out.", holder)
        return kept

    async def _behind(self, row: RoadmapTicketRow, merged: Set[str], place: StartPlace) -> List[str]:
        """Give the reasons of the merged prerequisites that the checkout of the ticket lacks.

        Args:
            row (RoadmapTicketRow): The ticket judged.
            merged (Set[str]): The merged tickets.
            place (StartPlace): Where the ticket would start.

        Returns:
            List[str]: One reason per missing prerequisite, sorted.

        Notes:
            - A worktree that does not exist yet is not judged.
        """
        folder = self.root
        if place is StartPlace.WORKTREE:
            folder = TicketCheckout(self.root, row.id, self.config.git.development_branch).path()
            if not folder.is_dir():
                self.logger.debug("The worktree of %s does not exist yet, no checkout to judge.", row.id)
                return []
        missing = await self.checkout.missing(sorted(merged.intersection(row.prerequisites)), folder)
        self.logger.debug("The checkout of %s lacks %d merges.", row.id, len(missing))
        return [self.BEHIND_REASON.format(ticket=prerequisite) for prerequisite in missing]

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self, row: RoadmapTicketRow) -> List[str]:
        """Give the paths one ticket holds: its plan files and its areas.

        Args:
            row (RoadmapTicketRow): The ticket.

        Returns:
            List[str]: The sorted paths, once each.
        """
        paths = sorted({*self._files(row.id), *self.areas.paths(row)})
        self.logger.debug("%s holds %d paths.", row.id, len(paths))
        return paths

    def conflicts(self, rows: Sequence[RoadmapTicketRow]) -> List[Tuple[str, str]]:
        """Pair the tickets of a group that cannot run together.

        Args:
            rows (Sequence[RoadmapTicketRow]): The tickets of the group.

        Returns:
            List[Tuple[str, str]]: One (earlier ID, later ID) pair, in the order of ``rows``, for each two tickets
            that share a path that is not mergeable on both sides.
        """
        held = [(row.id, self.paths(row)) for row in rows]
        found: List[Tuple[str, str]] = []
        for index, (earlier, own) in enumerate(held):
            for later, other in held[index + 1 :]:
                if any(
                    not (self.mergeable.is_mergeable(path) and self.mergeable.is_mergeable(shared))
                    for path, shared in self.shared(own, other)
                ):
                    found.append((earlier, later))
        self.logger.debug("Found %d conflicts among %d tickets.", len(found), len(held))
        return found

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

    def record_refusal(self, verdict: StartVerdict) -> List[str]:
        """Record each new reason that holds a ticket whose plan is approved.

        Args:
            verdict (StartVerdict): The verdict of the start rule.

        Returns:
            List[str]: The reasons written, empty when nothing is written.
        """
        plan = TicketPlanFile(self.root / self.TICKETS_FOLDER / verdict.ticket)
        approved = plan.exists() and plan.approved()
        self.logger.debug("The plan of %s is approved: %s.", verdict.ticket, approved)
        return self.queue.record_refusal(verdict, approved)

    def record_start(self, ticket_id: str) -> None:
        """Record the start of the build run of a ticket.

        Args:
            ticket_id (str): The ticket.
        """
        self.queue.record_start(ticket_id)

    async def force(self, row: RoadmapTicketRow, verdict: StartVerdict) -> List[str]:
        """Start a held ticket on the person's word, after the judgement of the same row.

        Args:
            row (RoadmapTicketRow): The ticket forced.
            verdict (StartVerdict): Its verdict.

        Returns:
            List[str]: The reasons that still refuse the start, empty when the ticket starts.

        Notes:
            - With a team, the people overlapped are told and the record is published, and **a record that cannot be
              published still refuses the start**.
            - A start that nothing refuses is logged in the ticket's ``PROGRESS.md``, one event per reason skipped.
        """
        for reason in verdict.reasons:
            self.logger.warning("Forcing %s past: %s", row.id, reason)
        refusals = self.unforceable(verdict)
        if self.team is None:
            self.logger.debug("No team condition, nobody to tell about %s.", row.id)
        else:
            await self.team.forced(row.id, verdict.reasons)
            unpublished = await self.team.publish(row.id, self.paths(row))
            if unpublished is not None:
                refusals.append(unpublished)
        if not refusals:
            progress = TicketProgressFile(self.root / self.TICKETS_FOLDER / row.id)
            progress.create()
            for reason in verdict.reasons:
                progress.add_event(self.FORCED_EVENT.format(reason=reason))
        self.logger.info("The forced start of %s is refused by %d reasons.", row.id, len(refusals))
        return refusals

    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict:
        """Judge whether one ticket may start.

        Args:
            row (RoadmapTicketRow): The ticket judged.
            group (Sequence[str]): The IDs of the tickets of the group.
            running (Set[str]): The group tickets started by this process, the ticket excluded.

        Returns:
            StartVerdict: Done, in review, held with its reasons, or ready with its place.

        Notes:
            - With a team, a ready verdict has published the record of the ticket.
        """
        self.notes = []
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
            unread: List[str] = []
            if self.team is not None:
                unread = await self.team.read(row.id)
                self.notes = list(self.team.notes)
            reasons.extend(self._prerequisite(name) for name in sorted(row.prerequisites) if name not in done)
            reasons.extend(self._unmerged(own, finished, merged, row))
            paths = self.paths(row)
            holders = [
                (holder, sorted({*files, *self.areas.held(holder)}))
                for holder, files in await self._kept(row, group, running)
            ]
            locks, mergeable_only = self._locks(paths, holders)
            if mergeable_only:
                place = StartPlace.WORKTREE
            reasons.extend(await self._behind(row, merged, place))
            reasons.extend(locks)
            if self.team is not None:
                reasons.extend(unread)
                reasons.extend(self._locks(paths, self.team.holders)[0])
            if self.limit.over_machine_limit():
                reasons.append(self.LIMIT_REASON)
        unassigned = self.assignee.reason(row.id) if self.assignee is not None else None
        if unassigned is not None:
            reasons.append(unassigned)
        waiting = await self.phase.reason(row, done)
        if waiting is not None:
            reasons.append(waiting)
        if not reasons and self.team is not None:
            self.logger.debug("Publishing the record.")
            unpublished = await self.team.publish(row.id, self.paths(row))
            if unpublished is not None:
                reasons.append(unpublished)
        if reasons:
            self.logger.info("The ticket %s is held by %d reasons.", row.id, len(reasons))
            return StartVerdict(ticket=row.id, state=StartState.HELD, reasons=reasons)
        self.logger.info("The ticket %s is ready, in %s.", row.id, place.value)
        return StartVerdict(ticket=row.id, state=StartState.READY, place=place)
