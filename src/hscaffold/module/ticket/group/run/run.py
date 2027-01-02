from __future__ import annotations

# Standard library imports
import asyncio
from asyncio import Task
from logging import Logger, getLogger
from pathlib import Path
from re import fullmatch
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from hscaffold.module.ticket.finish.factory.factory import TicketFinishFactory
from hscaffold.module.ticket.group.checkout.checkout import TicketCheckout
from hscaffold.module.ticket.group.choice.choice import TicketStartChoice
from hscaffold.module.ticket.group.group import TicketGroup
from hscaffold.module.ticket.group.pilot.pilot import TicketPilots
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory
from hscaffold.module.ticket.run.run import TicketRun
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule


class TicketGroupRun(AsyncRunnable):
    """The run of a group of tickets: each starts when the start rule allows (UC-F5-09, FL-F5-03).

    Attributes:
        POLL_INTERVAL_S (ClassVar[float]): The seconds to wait before judging again when the machine is over its limits.
        START_LINE (ClassVar[str]): The line printed when a ticket starts.
        HELD_LINE (ClassVar[str]): The line printed for a ticket still held at the end.
        LEFT_OUT_LINE (ClassVar[str]): The line printed for a ticket left out.
        STOPPED_LINE (ClassVar[str]): The line printed for a ticket whose run stopped.
        PILOT_REASON (ClassVar[str]): The reason of a ticket that waits for the pilot tickets of its phase.
        CAP_REASON (ClassVar[str]): The reason of a ticket that only the team's cap leaves out.
        FORCED_LINE (ClassVar[str]): The line printed for a ticket started past its held reasons.
        root (Path): The main checkout.
        refs (Sequence[str]): The references of the group.
        console (TerminalConsole): The console everything is printed through.
        adapter (Optional[AiToolAdapter]): The adapter that runs the agents.
        limit (Optional[LimitGate]): The shared limit gate, built from the configuration when ``None``.
        group (Optional[TicketGroup]): The group resolver, a new one when ``None``.
        rule (Optional[StartRule]): The start rule, built from the configuration when ``None``.
        host (Optional[GitHostAdapter]): The Git host adapter of the finish, the configured one when ``None``.
        assignee (Optional[TicketAssignee]): The claim of the tickets, built in ``initialize`` when ``None``.
        force (bool): Whether a held ticket starts on the person's word.
        pilots (bool): Whether the pilot tickets of a phase start first, unless the configuration turns them off.
        choice (TicketStartChoice): The choice of the tickets that start together.
        pilot (TicketPilots): The chooser of the pilot tickets.
        forced (List[str]): The tickets started past held reasons, in start order.
        own (List[str]): The tickets the person starting holds, empty until ``initialize``.
        finished (List[str]): The tickets whose finish ended with ``SUCCESS``.
        exit_code (ExitCode): ``FAILURE`` until ``run`` ends with no ticket stopped.
        started (List[str]): The tickets started, in start order.
        places (Dict[str, StartPlace]): Where each started ticket runs.
        timeline (List[Tuple[str, str]]): ``start`` or ``end`` with a ticket, in the order they happened.
        held (Dict[str, List[str]]): The reasons of each ticket still held at the end.
        left_out (List[str]): The done tickets, then those judged done or in review.
        stopped (List[str]): The tickets whose run raised or did not end with success.
        single (Optional[TicketRun]): The run of the one ticket, when the group is one ticket.
        config (Optional[HarnessConfig]): The configuration, read for a group.
        rows (List[RoadmapTicketRow]): The tickets of the group that are not done.
        runs (Dict[str, Task[ExitCode]]): The runs going, by ticket.
        logger (Logger): The logger of the class.

    Notes:
        - A ticket is never started twice: it leaves the pending list when it starts.
        - Each pass starts the largest set of ready tickets that can run together, within the team's cap (BR-F5-17).
        - **Forcing never starts a done ticket, nor one the assignee condition refuses** (BR-F5-08).
        - **Forcing never starts a group ticket whose plan is missing or not approved** (UC-F5-04), and it waits
          for a machine over its limits (BR-F5-09). Neither is logged or published as forced.
        - One ticket takes no pilot and no cap.
        - Held tickets are reported but do not fail the run.
        - The tickets are claimed in ``initialize``, before any agent starts (BR-F5-11).
        - **A ticket of someone else never runs, not even to be finished or reviewed.**
        - One ticket runs through ``TicketRun`` directly, so that a run that started before resumes, but it is held
          first when a prerequisite or a file keeps it from starting.
        - A run that ends with the push approved is finished: one commit and one pull request (UC-F5-08). The exit
          code of the finish is then the ticket's.
        - **A run that ends awaiting the code review is never finished** (BR-F5-07).
        - Each refusal of an approved ticket is recorded in its ``PROGRESS.md``, but that of a forced ticket which
          only waits for the machine, and each start of a build run too (REQ-T06-33).
        - One ticket that is approved, complete and not merged counts as done for the start rule, yet runs, so that
          it is finished.
    """

    POLL_INTERVAL_S: ClassVar[float] = 5.0
    START_LINE: ClassVar[str] = "{ticket}: started in its {place}"
    HELD_LINE: ClassVar[str] = "{ticket}: held. {reasons}"
    LEFT_OUT_LINE: ClassVar[str] = "{ticket}: {state}, left out"
    STOPPED_LINE: ClassVar[str] = "{ticket}: stopped. {cause}"
    PILOT_REASON: ClassVar[str] = "The pilot tickets of the phase start first: {pilots}."
    CAP_REASON: ClassVar[str] = "The team's cap of {cap} tickets at once is reached."
    FORCED_LINE: ClassVar[str] = "{ticket}: forced past {count} reasons"

    def __init__(
        self,
        root: Path,
        refs: Sequence[str],
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        limit: Optional[LimitGate] = None,
        group: Optional[TicketGroup] = None,
        rule: Optional[StartRule] = None,
        host: Optional[GitHostAdapter] = None,
        assignee: Optional[TicketAssignee] = None,
        force: bool = False,
        pilots: bool = True,
        choice: Optional[TicketStartChoice] = None,
        pilot: Optional[TicketPilots] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            root (Path): The main checkout.
            refs (Sequence[str]): The references of the group.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter that runs the agents, the configured one when ``None``.
            limit (Optional[LimitGate]): The limit gate, built from the configuration when ``None``.
            group (Optional[TicketGroup]): The group resolver, a new one when ``None``.
            rule (Optional[StartRule]): The start rule, built from the configuration when ``None``.
            host (Optional[GitHostAdapter]): The Git host adapter, the configured one when ``None``.
            assignee (Optional[TicketAssignee]): The claim of the tickets, a new one when ``None``.
            force (bool): Whether a held ticket starts on the person's word.
            pilots (bool): Whether the pilot tickets of a phase start first.
            choice (Optional[TicketStartChoice]): The choice of the set, a new one when ``None``.
            pilot (Optional[TicketPilots]): The chooser of the pilots, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.refs = refs
        self.console = console if console else TerminalConsole()
        self.adapter = adapter
        self.limit = limit
        self.group = group
        self.rule = rule
        self.host = host
        self.assignee = assignee
        self.force = force
        self.pilots = pilots
        self.choice = choice if choice else TicketStartChoice()
        self.pilot = pilot if pilot else TicketPilots(root)
        self.forced: List[str] = []
        self.own: List[str] = []
        self.finished: List[str] = []
        self.exit_code = ExitCode.FAILURE
        self.started: List[str] = []
        self.places: Dict[str, StartPlace] = {}
        self.timeline: List[Tuple[str, str]] = []
        self.held: Dict[str, List[str]] = {}
        self.left_out: List[str] = []
        self.stopped: List[str] = []
        self.single: Optional[TicketRun] = None
        self.config: Optional[HarnessConfig] = None
        self.rows: List[RoadmapTicketRow] = []
        self.runs: Dict[str, Task[ExitCode]] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _only_limit(self) -> bool:
        """Tell whether a held ticket is held by the machine limits alone.

        Returns:
            bool: ``True`` when at least one held ticket has no other reason.
        """
        return any(reasons == [StartRule.LIMIT_REASON] for reasons in self.held.values())

    def _report_held(self) -> None:
        """Print one line for each held ticket."""
        for ticket_id, reasons in self.held.items():
            self.logger.info("The ticket %s stays held.", ticket_id)
            self.console.line(LineKind.WAITING, self.HELD_LINE.format(ticket=ticket_id, reasons=" ".join(reasons)))

    def _finish(self, ticket_id: str, task: Task[ExitCode]) -> None:
        """Record the end of one run, and a stop when it raised or did not succeed.

        Args:
            ticket_id (str): The ticket.
            task (Task[ExitCode]): The ended task.
        """
        self.timeline.append(("end", ticket_id))
        cause = ""
        if task.cancelled():
            cause = "Its run was cancelled."
        elif task.exception() is not None:
            cause = type(task.exception()).__name__
        elif task.result() != ExitCode.SUCCESS:
            cause = "Its run did not end with success."
        if cause:
            self.logger.warning("The run of %s stopped: %s", ticket_id, cause)
            self.stopped.append(ticket_id)
            self.console.line(LineKind.FAILED, self.STOPPED_LINE.format(ticket=ticket_id, cause=cause))
        else:
            self.logger.info("The run of %s ended with success.", ticket_id)

    def _start(self, ticket_id: str, place: StartPlace) -> None:
        """Start the run of one ticket as a task.

        Args:
            ticket_id (str): The ticket.
            place (StartPlace): Where it runs.
        """
        self.started.append(ticket_id)
        self.places[ticket_id] = place
        self.timeline.append(("start", ticket_id))
        self.console.line(LineKind.RUNNING, self.START_LINE.format(ticket=ticket_id, place=place.value))
        self.runs[ticket_id] = asyncio.ensure_future(self._execute(ticket_id, place))
        self.logger.info("Started %s in its %s.", ticket_id, place.value)

    def _leave_out(self, ticket_id: str, state: StartState) -> None:
        """Leave one ticket out of the run.

        Args:
            ticket_id (str): The ticket.
            state (StartState): Why: done or in review.
        """
        self.left_out.append(ticket_id)
        self.logger.info("Left out %s: %s.", ticket_id, state.value)
        self.console.line(LineKind.SKIPPED, self.LEFT_OUT_LINE.format(ticket=ticket_id, state=state.value))

    def _resolver(self) -> TicketGroup:
        """Give the group resolver, building one when there is none yet.

        Returns:
            TicketGroup: The resolver of the run.
        """
        if self.group is None:
            self.logger.debug("No group resolver yet, a new one is built.")
            self.group = TicketGroup(self.root, self.console)
        return self.group

    def _max_running(self) -> Optional[int]:
        """Give the team's cap on tickets at once.

        Returns:
            Optional[int]: The cap, ``None`` when the configuration sets none.
        """
        if self.config is None or self.config.tickets is None:
            self.logger.debug("No tickets section, so no cap on tickets at once.")
            return None
        return self.config.tickets.max_running

    def _choose(self, rule: StartRule, ready: List[RoadmapTicketRow]) -> List[RoadmapTicketRow]:
        """Choose the ready tickets that start together, and hold those that only the cap leaves out.

        Args:
            rule (StartRule): The start rule.
            ready (List[RoadmapTicketRow]): The ready tickets.

        Returns:
            List[RoadmapTicketRow]: The chosen tickets, most work after them first.
        """
        if not ready:
            self.logger.debug("No ready ticket to choose from.")
            return []
        rows = {row.id: row for row in ready}
        order = self.choice.order(list(rows), self._resolver().roadmap.rows())
        conflicts = rule.conflicts(ready)
        maximum = self._max_running()
        cap = None if maximum is None else maximum - len(self.runs)
        chosen = self.choice.largest(order, conflicts, cap)
        if maximum is not None:
            for ticket_id in self.choice.largest(order, conflicts):
                if ticket_id not in chosen:
                    self.logger.info("The cap leaves out %s.", ticket_id)
                    self.held[ticket_id] = [self.CAP_REASON.format(cap=maximum)]
        return [rows[ticket_id] for ticket_id in chosen]

    def _after_pilots(self, ready: List[RoadmapTicketRow], pilots: List[str]) -> List[RoadmapTicketRow]:
        """Hold each ready ticket that must wait for the pilots.

        Args:
            ready (List[RoadmapTicketRow]): The ready tickets.
            pilots (List[str]): The pilot tickets, none when nothing is to rehearse.

        Returns:
            List[RoadmapTicketRow]: The tickets that may start now.
        """
        if not pilots:
            self.logger.debug("No pilot, so each ready ticket may start.")
            return ready
        reason = self.PILOT_REASON.format(pilots=", ".join(pilots))
        for row in ready:
            if row.id not in pilots:
                self.logger.info("The ticket %s waits for the pilots.", row.id)
                self.held[row.id] = [reason]
        return [row for row in ready if row.id in pilots]

    async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None:
        """Claim the tickets, then build the start rule with its assignee condition when none was given.

        Args:
            ticket_ids (Sequence[str]): The tickets to claim.
            config (HarnessConfig): The configuration of the harness.
            limit (LimitGate): The limit gate of the start rule.
        """
        assignee = self.assignee if self.assignee else TicketAssignee(self.root, self.console)
        self.assignee = assignee
        self.own = await assignee.ensure(ticket_ids)
        self.logger.info("The person starting holds %d of %d tickets.", len(self.own), len(ticket_ids))
        if self.rule is None:
            condition = StartAssignee(self.own, assignee.active())
            self.rule = StartRule(self.root, config, limit, assignee=condition)

    async def _overrides(self, rule: StartRule, row: RoadmapTicketRow, verdict: StartVerdict) -> bool:
        """Force a held ticket when asked to, else hold it with its reasons.

        Args:
            rule (StartRule): The start rule.
            row (RoadmapTicketRow): The held ticket.
            verdict (StartVerdict): Its verdict.

        Returns:
            bool: ``True`` when the ticket is forced and may start, ``False`` when it stays held.
        """
        reasons = list(verdict.reasons)
        waits = self.force and StartRule.LIMIT_REASON in reasons and not rule.unforceable(verdict)
        if waits:
            self.logger.debug("The forced ticket %s only waits for the machine, so nothing is recorded.", row.id)
        else:
            rule.record_refusal(verdict)
        if self.force and StartRule.PLAN_REASON.format(ticket=row.id) in reasons:
            self.logger.info("The ticket %s is not forced: its plan is not approved.", row.id)
        elif self.force and StartRule.LIMIT_REASON in reasons:
            self.logger.info("The ticket %s is not forced while the machine is over its limits.", row.id)
            if waits:
                reasons = [StartRule.LIMIT_REASON]
        elif self.force:
            self.logger.debug("Forcing the start.")
            refusals = await rule.force(row, verdict)
            if not refusals:
                self.forced.append(row.id)
                self.console.line(LineKind.WAITING, self.FORCED_LINE.format(ticket=row.id, count=len(reasons)))
                self.logger.info("Forced %s past %d reasons.", row.id, len(reasons))
                return True
            reasons.extend(refusal for refusal in refusals if refusal not in reasons)
        self.logger.debug("The ticket %s is held by %d reasons.", row.id, len(reasons))
        self.held[row.id] = reasons
        return False

    async def _apply(self, rule: StartRule, row: RoadmapTicketRow, verdict: StartVerdict) -> None:
        """Apply one verdict: start the ticket, leave it out or hold it.

        Args:
            rule (StartRule): The start rule.
            row (RoadmapTicketRow): The ticket judged.
            verdict (StartVerdict): The verdict of the start rule.
        """
        self.logger.debug("The verdict of %s is %s.", verdict.ticket, verdict.state.value)
        match verdict.state:
            case StartState.READY:
                match verdict.place:
                    case StartPlace.CHECKOUT | StartPlace.WORKTREE:
                        rule.record_start(verdict.ticket)
                        self._start(verdict.ticket, verdict.place)
            case StartState.DONE | StartState.REVIEW:
                self._leave_out(verdict.ticket, verdict.state)
            case StartState.HELD:
                if await self._overrides(rule, row, verdict):
                    rule.record_start(row.id)
                    self._start(row.id, StartPlace.CHECKOUT)

    async def _awaits_finish(self, rule: StartRule, ticket_id: str) -> bool:
        """Tell whether a done ticket is approved and complete, but not yet merged, so its finish is still to run.

        Args:
            rule (StartRule): The start rule.
            ticket_id (str): The ticket.

        Returns:
            bool: ``True`` when the run of the ticket must go on to its finish.
        """
        if ticket_id in await rule.done.merged():
            self.logger.debug("The ticket %s is merged, so nothing is left to finish.", ticket_id)
            return False
        complete = await rule.record.complete(ticket_id)
        self.logger.debug("The ticket %s awaits its finish: %s.", ticket_id, complete)
        return complete

    async def _record_single_start(self, rule: StartRule, ticket_id: str) -> None:
        """Record the start of the one ticket, when its run is a build run.

        Args:
            rule (StartRule): The start rule.
            ticket_id (str): The ticket.

        Notes:
            - A run whose plan is not approved stops at its gate, and a complete run builds nothing.
        """
        plan = TicketPlanFile(self.root / StartRule.TICKETS_FOLDER / ticket_id)
        if not plan.approved() or await rule.record.complete(ticket_id):
            self.logger.debug("The run of %s is no build run.", ticket_id)
            return
        rule.record_start(ticket_id)

    async def _close_out(self, folder: Path, ticket_id: str, run: TicketRun) -> ExitCode:
        """Finish one ticket whose run ended with the push approved.

        Args:
            folder (Path): The checkout the ticket ran in.
            ticket_id (str): The ticket.
            run (TicketRun): The ended run.

        Returns:
            ExitCode: The exit code of the finish, or that of the run when nothing is to finish.
        """
        if not run.push_approved or run.exit_code != ExitCode.SUCCESS:
            self.logger.debug("The run of %s is not finished.", ticket_id)
            return run.exit_code
        finish = TicketFinishFactory(folder, ticket_id, self.console, self.host).create()
        await finish.execute()
        if finish.exit_code == ExitCode.SUCCESS:
            self.finished.append(ticket_id)
            self.logger.info("The ticket %s is finished.", ticket_id)
        return finish.exit_code

    async def _held_single(self, rule: StartRule, row: RoadmapTicketRow) -> bool:
        """Tell whether the one ticket is held by its assignee, a prerequisite or a file, which its run cannot judge.

        Args:
            rule (StartRule): The start rule.
            row (RoadmapTicketRow): The ticket.

        Returns:
            bool: ``True`` when it is held, its reasons then in ``held``, or left out because it is done.
                ``False`` when it may run, to be finished included.
        """
        verdict = await rule.judge(row, [row.id], set())
        if verdict.state is StartState.DONE and not await self._awaits_finish(rule, row.id):
            self._leave_out(row.id, verdict.state)
            return True
        own = {
            StartRule.STARTED_REASON.format(ticket=row.id),
            StartRule.PLAN_REASON.format(ticket=row.id),
            StartRule.LIMIT_REASON,
        }
        reasons = [reason for reason in verdict.reasons if reason not in own]
        unassigned = rule.assignee.reason(row.id) if rule.assignee is not None else None
        if unassigned is not None and unassigned not in reasons:
            reasons.append(unassigned)
        if reasons:
            held = StartVerdict(ticket=row.id, state=StartState.HELD, reasons=reasons)
            return not await self._overrides(rule, row, held)
        self.logger.debug("The ticket %s is not held before its own gate.", row.id)
        return False

    async def _execute(self, ticket_id: str, place: StartPlace) -> ExitCode:
        """Run one ticket in its place.

        Args:
            ticket_id (str): The ticket.
            place (StartPlace): The main checkout or a worktree.

        Returns:
            ExitCode: The exit code of the ticket's run.
        """
        folder = self.root
        self.logger.debug("Running %s in its %s.", ticket_id, place.value)
        match place:
            case StartPlace.WORKTREE:
                branch = self.config.git.development_branch if self.config else "develop"
                folder = await TicketCheckout(self.root, ticket_id, branch).create()
            case StartPlace.CHECKOUT:
                folder = self.root
        run = TicketRunFactory(folder, ticket_id, self.console, self.adapter, limit=self.limit).create()
        await run.execute()
        self.logger.debug("The run of %s ended with %s.", ticket_id, run.exit_code.name)
        return await self._close_out(folder, ticket_id, run)

    async def _pilot_tickets(self, rule: StartRule) -> List[str]:
        """Name the pilot tickets of the phases the group names.

        Args:
            rule (StartRule): The start rule.

        Returns:
            List[str]: The pilots, empty when pilots are off, no phase is named or each new kind is rehearsed.
        """
        configured = self.config is None or self.config.tickets is None or self.config.tickets.pilots
        references = (ref.strip() for ref in self.refs)
        phases = [ref for ref in references if fullmatch(TicketGroup.PHASE_REFERENCE, ref)]
        if not self.pilots or not configured or not phases:
            self.logger.debug("No pilot is chosen for this group.")
            return []
        group = self._resolver()
        rows = group.roadmap.rows()
        merged = await rule.done.merged()
        pilots: List[str] = []
        for phase in phases:
            earlier = [row for row in rows if int(row.id[1:].split(".")[0]) < int(phase[1:])]
            found = self.pilot.pilots(group.members([phase]), earlier, merged)
            pilots.extend(ticket_id for ticket_id in found if ticket_id not in pilots)
        self.logger.debug("The group has %d pilot tickets.", len(pilots))
        return pilots

    async def _pass(self, pending: List[RoadmapTicketRow], rule: StartRule) -> List[RoadmapTicketRow]:
        """Judge each pending ticket once, then start the largest set of the ready ones.

        Args:
            pending (List[RoadmapTicketRow]): The tickets not yet started or left out.
            rule (StartRule): The start rule.

        Returns:
            List[RoadmapTicketRow]: The tickets still pending.
        """
        self.held = {}
        self.logger.debug("Judging %d pending tickets.", len(pending))
        names = [row.id for row in self.rows]
        ready: List[RoadmapTicketRow] = []
        for row in pending:
            verdict = await rule.judge(row, names, set(self.runs))
            match verdict.state:
                case StartState.READY:
                    ready.append(row)
                case StartState.DONE | StartState.REVIEW | StartState.HELD:
                    await self._apply(rule, row, verdict)
        if ready:
            ready = self._after_pilots(ready, await self._pilot_tickets(rule))
        for row in self._choose(rule, ready):
            await self._apply(rule, row, await rule.judge(row, names, set(self.runs)))
        return [row for row in pending if row.id not in self.started and row.id not in self.left_out]

    async def _wait(self) -> None:
        """Wait for the first run to end, then record each run that ended."""
        await asyncio.wait(list(self.runs.values()), return_when=asyncio.FIRST_COMPLETED)
        self.logger.debug("A run of %d ended.", len(self.runs))
        for ticket_id in [name for name, task in self.runs.items() if task.done()]:
            self._finish(ticket_id, self.runs.pop(ticket_id))

    async def _loop(self, rule: StartRule) -> None:
        """Judge, start and wait until every ticket is started, left out or held.

        Args:
            rule (StartRule): The start rule.
        """
        pending = list(self.rows)
        self.logger.debug("Judging %d tickets.", len(pending))
        while pending or self.runs:
            pending = await self._pass(pending, rule)
            if self.runs:
                await self._wait()
            elif pending and self._only_limit():
                self.logger.debug("The machine is over its limits, so the group waits.")
                await asyncio.sleep(self.POLL_INTERVAL_S)
            else:
                break
        self._report_held()

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Claim the tickets, then build the run of the one ticket, or resolve the group and build the start rule."""
        group = self._resolver()
        if group.is_single(self.refs):
            self.logger.debug("The group is one ticket.")
            ticket_id = self.refs[0].strip()
            config = group.harness()
            self.limit = self.limit if self.limit else LimitGate(MachineMeter(), config.orchestrator)
            self.logger.debug("Claiming the ticket.")
            await self._claim([ticket_id], config, self.limit)
            self.rows = group.members(self.refs)
            self.single = TicketRunFactory(self.root, ticket_id, self.console, self.adapter, limit=self.limit).create()
            return
        config = group.harness()
        self.config = config
        self.rows = await group.resolve(self.refs)
        self.left_out = list(group.left_out)
        self.limit = self.limit if self.limit else LimitGate(MachineMeter(), config.orchestrator)
        self.logger.debug("Claiming the group.")
        await self._claim([row.id for row in self.rows], config, self.limit)
        self.logger.info("The group holds %d tickets to judge.", len(self.rows))

    async def run(self) -> None:
        """Run the one ticket, or start each ticket of the group as the start rule allows."""
        if self.single is not None:
            if self.rule is not None and await self._held_single(self.rule, self.rows[0]):
                self._report_held()
                self.exit_code = ExitCode.SUCCESS
                return
            if self.rule is not None:
                await self._record_single_start(self.rule, self.rows[0].id)
            self.started.append(self.rows[0].id)
            self.places[self.rows[0].id] = StartPlace.CHECKOUT
            self.timeline.append(("start", self.rows[0].id))
            await self.single.execute()
            self.exit_code = await self._close_out(self.root, self.rows[0].id, self.single)
            self.timeline.append(("end", self.rows[0].id))
            return
        if self.rule is None:
            self.logger.warning("The group was not initialised, so nothing starts.")
            return
        await self._loop(self.rule)
        self.exit_code = ExitCode.FAILURE if self.stopped else ExitCode.SUCCESS
        self.logger.info("Started %d tickets, %d stopped.", len(self.started), len(self.stopped))

    async def close(self) -> None:
        """Cancel and await every run still going."""
        tasks = list(self.runs.values())
        for task in tasks:
            task.cancel()
        if tasks:
            self.logger.debug("Cancelled %d runs.", len(tasks))
            await asyncio.gather(*tasks, return_exceptions=True)
        self.runs = {}
