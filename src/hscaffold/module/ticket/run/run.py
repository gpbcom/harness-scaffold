from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set
from uuid import uuid4

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalError, SEJournalPlanChanged
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.explanation.explanation import TicketExplanation
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.notify.notify import TicketMomentNotifier
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from hscaffold.module.ticket.review.agent.agent import ReviewAgent
from hscaffold.module.ticket.review.fix.fix import ReviewFixRound
from hscaffold.module.ticket.review.review import TicketReview
from hscaffold.module.ticket.run.exception import SETicketRunDoneFailed
from hscaffold.module.ticket.run.gate.gate import TicketRunGate
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave


class TicketRun(AsyncRunnable):
    """The whole run of one ticket: the gate, the journal, the waves, the review, its documents and clean-up (UC-F5-04).

    Attributes:
        RESUMED_EVENT (ClassVar[str]): The event of a run that resumes a stopped one.
        WAVE_EVENT (ClassVar[str]): The event of a wave that is done.
        RERUN_CHANGED_EVENT (ClassVar[str]): The event of an integrated task that runs again, its material fields
            changed.
        RERUN_UNDEFINED_EVENT (ClassVar[str]): The event of an integrated task that runs again, no definition of it
            recorded.
        DONE_LINE (ClassVar[str]): The line printed when every task is integrated.
        START_LINE (ClassVar[str]): The line printed when a wave starts.
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        console (TerminalConsole): The console everything is printed through.
        adapter (Optional[AiToolAdapter]): The adapter that runs the agents, the configured one when ``None``.
        load (Optional[TicketTestLoad]): What checks that tests load, one of the configuration when ``None``.
        limit (LimitGate): The limit of agents at once.
        routing (Optional[AgentRouting]): The tool of each agent kind, built by ``initialize`` when neither it nor
            an adapter is given, ``None`` when every agent runs on ``adapter``.
        exit_code (ExitCode): ``FAILURE`` until ``run`` has ended, then ``SUCCESS``.
        passed (bool): Whether the gate passed.
        started (bool): Whether ``initialize`` ended, so that no gate refused the run.
        moment (str): What tells the notifications of this run from those of another, set at its launch.
        push_approved (bool): Whether a person approved the push of a complete ticket, read by ``initialize``.
        failed (bool): Whether ``run`` raised, so its failure was sent and ``close`` sends no stop.
        waves (List[List[PlanTask]]): The waves of the plan.
        plan_tasks (List[PlanTask]): Every task of the plan.
        recorder (Optional[JournalRecorder]): The journal of the run.
        progress (TicketProgressFile): The progress file of the ticket.
        wave (Optional[TicketWave]): The runner of the waves.
        logger (Logger): The logger of the class.

    Notes:
        - **Nothing but the approval event is written before the gate passes.**
        - The review is part of the run: once it approves, the explainer writes ``EXPLAIN.md`` and
          ``IMPLEMENTATION.md`` and the done check runs again, reusing its verdict while the code is unchanged.
        - **The push line awaiting the code review is written only when that done check passes** (UC-F5-06, UC-F5-07).
        - **The run commits and pushes nothing**: the commit and the pull request are not part of this run.
        - The journal gets a launch event with the pid of the run and an end event when it closes, so a run whose
          process died without an end event reads as stopped (REQ-T06-29).
        - The sinks of ``orchestrator.notify`` are told ``code-to-review`` before the push gate, ``run-failed`` when
          ``run`` raises, and ``run-stopped`` when a started run is closed without success or failure (REQ-T06-25).
        - **A run refused by a gate sends nothing,** and each run sends each of its moments once.
    """

    RESUMED_EVENT: ClassVar[str] = "Resumed: {done} of {total} tasks integrated"
    WAVE_EVENT: ClassVar[str] = "Wave {number}: {done} of {total} done"
    RERUN_CHANGED_EVENT: ClassVar[str] = "{task} runs again: its material fields changed"
    RERUN_UNDEFINED_EVENT: ClassVar[str] = "{task} runs again: the journal recorded no definition of it"
    DONE_LINE: ClassVar[str] = "Every task of {ticket} is integrated. Its files are in the working tree, uncommitted."
    START_LINE: ClassVar[str] = "Wave {number} of {count}: {tasks}"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        load: Optional[TicketTestLoad] = None,
        limit: Optional[LimitGate] = None,
        routing: Optional[AgentRouting] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter that runs the agents, the configured one when ``None``.
            load (Optional[TicketTestLoad]): The test loader, one of the configuration when ``None``.
            limit (Optional[LimitGate]): The limit of agents, when ``None`` a gate on a meter that reads the volume
                of the folder that holds the worktrees.
            routing (Optional[AgentRouting]): The tool of each agent kind. When ``None``, one of the configuration if
                no adapter is given either, else every agent runs on the adapter.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.console = console if console else TerminalConsole()
        self.adapter = adapter
        self.load = load
        self.limit = limit if limit else LimitGate(MachineMeter(temp_folder=WorktreeFolder(root, ticket_id).path))
        self.routing = routing
        self.exit_code = ExitCode.FAILURE
        self.passed = False
        self.started = False
        self.moment = ""
        self.push_approved = False
        self.failed = False
        self.waves: List[List[PlanTask]] = []
        self.plan_tasks: List[PlanTask] = []
        self.recorder: Optional[JournalRecorder] = None
        self.progress = TicketProgressFile(root / "docs" / "tickets" / ticket_id)
        self.wave: Optional[TicketWave] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _own_files(self, flow: TicketFlow) -> List[str]:
        """List the files the ticket owns: its folder, then each file of the plan once.

        Args:
            flow (TicketFlow): The flow that gives the folder of the ticket.

        Returns:
            List[str]: The own files.
        """
        owned = [flow.relative(flow.folder(self.ticket_id)) + "/"]
        for task in self.plan_tasks:
            for name in task.files:
                if name not in owned:
                    owned.append(name)
        self.logger.debug("The ticket %s owns %d files.", self.ticket_id, len(owned))
        return owned

    def _integrated(self) -> Set[str]:
        """Read the tasks the journal lists as integrated.

        Returns:
            Set[str]: Their ids.
        """
        journal = self.recorder.journal() if self.recorder is not None else None
        if journal is None:
            self.logger.debug("The run of %s has no journal yet.", self.ticket_id)
            return set()
        return {task.id for task in journal.tasks if task.state == JournalTaskState.INTEGRATED}

    def _record_reruns(self, recorder: JournalRecorder, old: RunJournal, payload: List[Dict[str, JsonValue]]) -> None:
        """Write why each integrated task of an approved, changed plan runs again, before the journal adopts it.

        Args:
            recorder (JournalRecorder): The journal of the run.
            old (RunJournal): The journal as it was before the plan is adopted.
            payload (List[Dict[str, JsonValue]]): The task objects of the plan.

        Raises:
            SEJournalPlanInvalid: When a task of the plan has no valid id.
        """
        changed = recorder.planner.changed_definitions(old, payload)
        held = {task.id for task in self.plan_tasks}
        undefined = [task_id for task_id in recorder.planner.undefined_ids(old) if task_id in held]
        for task_id in changed:
            self.progress.add_event(self.RERUN_CHANGED_EVENT.format(task=task_id))
        for task_id in undefined:
            self.progress.add_event(self.RERUN_UNDEFINED_EVENT.format(task=task_id))
        self.logger.info(
            "%d tasks of %s run again: %s.",
            len(changed) + len(undefined),
            self.ticket_id,
            ", ".join([*changed, *undefined]) or "none",
        )

    def _routed(self, kind: AgentKind, adapter: AiToolAdapter) -> AiToolAdapter:
        """Find the adapter an agent of the run starts on.

        Args:
            kind (AgentKind): The kind of the agent.
            adapter (AiToolAdapter): The adapter of a run with no routing.

        Returns:
            AiToolAdapter: The adapter of the kind's tool, ``adapter`` when there is no routing.

        Raises:
            SERoutingToolMissingError: When the kind has no tool, or its tool has no adapter.
        """
        if self.routing is None:
            return adapter
        self.logger.debug("The %s agent is routed to %s.", kind.value, self.routing.tool_for(kind))
        return self.routing.adapter_for(kind)

    def _record_end(self) -> None:
        """Write the end event of the run, when it has a journal, without ever failing the clean-up."""
        try:
            if self.recorder is None or not self.recorder.exists():
                self.logger.debug("The run of %s has no journal, so no end event.", self.ticket_id)
                return
            self.recorder.record_event(JournalEventKind.END, by="engine")
        except SEJournalError as error:
            self.logger.warning("The end of the run of %s was not recorded: %s.", self.ticket_id, type(error).__name__)

    async def _remove_worktrees(self) -> None:
        """Remove every worktree of the ticket, unless the gate did not pass.

        Raises:
            SEGitError: When the clean-up fails after a successful run.
            OSError: When the clean-up fails after a successful run.
        """
        if not self.passed:
            self.logger.debug("The gate did not pass, so there is nothing to clean up.")
            return
        try:
            await WorktreeFolder(self.root, self.ticket_id).remove_all()
        except (SEGitError, OSError) as error:
            if self.exit_code == ExitCode.SUCCESS:
                self.logger.error("The clean-up of %s failed: %s.", self.ticket_id, type(error).__name__)
                raise
            self.logger.warning(
                "The clean-up of %s failed during a failed run: %s.", self.ticket_id, type(error).__name__
            )

    async def _notify(self, event: NotifyEvent) -> None:
        """Send one moment of the run through the sinks of the project.

        Args:
            event (NotifyEvent): The moment that needs the person.
        """
        profile = self.adapter.desktop_profile() if self.adapter else None
        await TicketMomentNotifier(self.root).notify(event, self.ticket_id, profile, moment=self.moment)
        self.logger.debug("Dealt with the event %s of %s.", event.value, self.ticket_id)

    async def _complete(self) -> None:
        """Run the waves with work left, then review the ticket, explain it, check it again and print the closing line.

        Raises:
            SERoutingToolMissingError: When an agent kind has no tool, or its tool has no adapter.
            SETicketReviewBlocked: When blocking findings stay after the fix rounds.
            SETicketReviewFixFailed: When a fix round fails.
            SETicketReviewNoVerdict: When the reviewer gives no verdict.
            SETicketExplanationLinkBroken: When the documents still hold broken links.
            SETicketExplanationNoAnswer: When the explainer gives no valid answer.
            SETicketRunDoneFailed: When the done check after the explanation documents has not passed.
        """
        if self.recorder is None or self.adapter is None or self.load is None:
            self.logger.error("The run of %s was not initialised.", self.ticket_id)
            return
        if self.push_approved:
            self.console.line(LineKind.DONE, self.DONE_LINE.format(ticket=self.ticket_id))
            self.exit_code = ExitCode.SUCCESS
            self.logger.info("The push of %s is approved, so nothing runs.", self.ticket_id)
            return
        integrator = self._routed(AgentKind.INTEGRATOR, self.adapter)
        integration = TicketIntegration(
            self.root, self.ticket_id, self.plan_tasks, self.recorder, self.progress, integrator
        )
        runner = TicketWave(
            self.root,
            self.ticket_id,
            self.plan_tasks,
            self.adapter,
            self.recorder,
            integration,
            self.progress,
            self.load,
            self.limit,
            self.routing,
        )
        self.wave = runner
        for number, wave in enumerate(self.waves, start=1):
            integrated = self._integrated()
            left = [task for task in wave if task.id not in integrated]
            if not left:
                self.logger.debug("Wave %d has no task left.", number)
                continue
            names = ", ".join(task.id for task in left)
            self.console.line(
                LineKind.RUNNING, self.START_LINE.format(number=number, count=len(self.waves), tasks=names)
            )
            await runner.complete(left)
            done = len([task for task in wave if task.id in self._integrated()])
            self.progress.add_event(self.WAVE_EVENT.format(number=number, done=done, total=len(wave)))
        fixer = ReviewFixRound(
            self.root, self.ticket_id, self.plan_tasks, self.adapter, self.load, integration, routing=self.routing
        )
        flow = TicketFlow(self.root, self.console)
        reviewer = ReviewAgent(self.root, TicketAgent(self.root, self._routed(AgentKind.REVIEWER, self.adapter)))
        own = self._own_files(flow)
        await TicketReview(self.root, self.ticket_id, own, fixer.fix, self.console, reviewer).review()
        explainer = TicketAgent(self.root, self._routed(AgentKind.EXPLAINER, self.adapter))
        await TicketExplanation(self.root, self.ticket_id, own, self.console, explainer).explain()
        report = await DoneCheck(self.root, self.console).check(self.ticket_id)
        if not report.passed:
            self.logger.error("The done check of %s failed after its documents.", self.ticket_id)
            raise SETicketRunDoneFailed(
                f"The done check of {self.ticket_id} has not passed after its explanation documents.",
                "Fix what the done check lists, then run the ticket again.",
            )
        await self._notify(NotifyEvent.CODE_TO_REVIEW)
        PushApprovalGate(self.root, self.console).await_review(self.ticket_id)
        self.console.line(LineKind.DONE, self.DONE_LINE.format(ticket=self.ticket_id))
        self.exit_code = ExitCode.SUCCESS
        self.logger.info("Every task of %s is integrated, reviewed and explained.", self.ticket_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Pass the gate and check the routed tools, begin the journal, then remove the worktrees a killed run left.

        Raises:
            SETicketPlanNotApproved: When the plan is not approved, as the gate raises it.
            SETicketRunPathMissing: When a brief links a file that does not exist.
            SETicketPushAwaiting: When the ticket is complete and its push line awaits the code review.
            SETicketPushRefused: When an agent wrote the approval of the push.
            SERoutingToolMissingError: When an agent kind of the run has no tool, or its tool has no adapter.
            SERoutingToolUnavailableError: When a routed tool is not installed or has no headless mode.
        """
        flow = TicketFlow(self.root, self.console)
        identifier = flow.ticket_id(self.ticket_id)
        if self.routing is None and self.adapter is None:
            self.routing = AgentRouting(flow.harness())
        adapter = self.adapter
        if adapter is None and self.routing is not None and self.routing.tool_names():
            adapter = self.routing.default_adapter()
        gate = TicketRunGate(self.root, self.console, adapter)
        self.adapter = await gate.check(identifier)
        plan = TicketPlanFile(flow.folder(identifier))
        self.plan_tasks = plan.tasks()
        self.waves = plan.waves()
        if self.routing is not None:
            kinds = [AgentKind(task.agent) for task in self.plan_tasks]
            await self.routing.check_available([*kinds, AgentKind.INTEGRATOR, AgentKind.REVIEWER, AgentKind.EXPLAINER])
        self.passed = True
        if self.load is None:
            self.load = TicketTestLoad(flow.harness())
        pending = await HandoffFile(self.root, identifier).folder()
        self.recorder = JournalRecorder(pending.parent.parent.parent, identifier)
        existed = self.recorder.exists()
        payload = [task.model_dump(mode="json", by_alias=True) for task in self.plan_tasks]
        own = self._own_files(flow)
        try:
            self.recorder.begin(own, payload)
        except SEJournalPlanChanged:
            self.logger.warning("The plan of %s changed and was approved again, so the journal adopts it.", identifier)
            old = self.recorder.journal()
            kept = list(old.own_files) if old is not None else []
            if old is not None:
                self._record_reruns(self.recorder, old, payload)
            self.recorder.adopt_plan([*kept, *[name for name in own if name not in kept]], payload)
        self.recorder.record_event(JournalEventKind.LAUNCH, by="engine", pid=os.getpid())
        self.moment = uuid4().hex
        await WorktreeFolder(self.root, identifier).remove_all()
        done = len(self._integrated())
        self.push_approved = await PushApprovalGate(self.root, self.console).check(
            identifier, complete=done >= len(self.plan_tasks)
        )
        if existed and done < len(self.plan_tasks):
            self.progress.add_event(self.RESUMED_EVENT.format(done=done, total=len(self.plan_tasks)))
        self.started = True
        self.logger.debug("Initialised the run of %s.", identifier)

    async def run(self) -> None:
        """Run the waves with work left, then review the ticket, explain it, check it again and print the closing line.

        Raises:
            SERoutingToolMissingError: When an agent kind has no tool, or its tool has no adapter.
            SETicketReviewBlocked: When blocking findings stay after the fix rounds.
            SETicketReviewFixFailed: When a fix round fails.
            SETicketReviewNoVerdict: When the reviewer gives no verdict.
            SETicketExplanationLinkBroken: When the documents still hold broken links.
            SETicketExplanationNoAnswer: When the explainer gives no valid answer.
            SETicketRunDoneFailed: When the done check after the explanation documents has not passed.
        """
        try:
            await self._complete()
        except Exception:
            self.logger.error("The run of %s failed, telling the person.", self.ticket_id)
            self.failed = True
            await self._notify(NotifyEvent.RUN_FAILED)
            raise

    async def close(self) -> None:
        """Remove every worktree of the ticket, write the end event of the run, then send that it stopped, if it did.

        Raises:
            SEGitError: When the clean-up fails after a successful run.
            OSError: When the clean-up fails after a successful run.

        Notes:
            - The worktrees are removed only when the gate passed.
            - A stop is sent when a started run neither succeeded nor sent its failure.
        """
        try:
            await self._remove_worktrees()
        finally:
            self._record_end()
            if self.started and self.exit_code != ExitCode.SUCCESS and not self.failed:
                self.logger.info("The run of %s stopped, telling the person.", self.ticket_id)
                await self._notify(NotifyEvent.RUN_STOPPED)
