from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffMissingError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.integration.forward.forward import ForwardedChange
from hscaffold.model.engine.orchestrator.worktree.integration.result.result import IntegrationResult
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.run.integrator.integrator import IntegratorAnswer
from hscaffold.model.module.ticket.run.refusal.refusal import HandoffRefusal
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.phase.graph.graph import CodeGraphPath
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.document.document import TicketDocumentGuard
from hscaffold.module.ticket.run.exception import SETicketRunConflictUnresolved
from hscaffold.module.ticket.run.prompt.prompt import WorkerPrompt


class TicketIntegration:
    """The integration of the pending hand-offs into the main checkout, and the record of what happened.

    Attributes:
        APPENDED_EVENT (ClassVar[str]): The event of a file appended to its task.
        CONFLICT_EVENT (ClassVar[str]): The event of a conflict the integrator resolved.
        FORWARD_EVENT (ClassVar[str]): The event of a change forwarded to the owner of its file.
        GIVEN_EVENT (ClassVar[str]): The event of a file given to a task by a proved claim.
        GRAPH_EVENT (ClassVar[str]): The event of a hand-off refused for holding code graphs.
        TESTS_AGENT (ClassVar[str]): The agent kind of the tasks that write the tests first.
        CONFIG_FILE (ClassVar[str]): The configuration file read for the integrator, in ``root``.
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        tasks (List[PlanTask]): Every task of the plan.
        recorder (JournalRecorder): The journal of the run.
        progress (TicketProgressFile): The progress file, where the events are written.
        adapter (AiToolAdapter): The adapter that runs the integrator.
        config (Optional[HarnessConfig]): The validated ``harness.yaml``, read from ``root`` when ``None``.
        journal (Optional[CallJournal]): The journal of the calls, the call's default when ``None``.
        throttle (Optional[MachineThrottle]): The throttle, the call's default when ``None``.
        credit (Optional[CreditCheck]): The credit check, the call's default when ``None``.
        ownership (Dict[str, List[str]]): The files of each task id, growing with the appended ones.
        handoffs (HandoffFile): The hand-offs of the ticket.
        git (GitProcess): The Git runner.
        graphs (CodeGraphPath): The reader that tells a code graph path.
        documents (TicketDocumentGuard): The guard of the ticket's own documents.
        forwarded (List[ForwardedChange]): The forwarded changes not taken yet, in order.
        logger (Logger): The logger of the class.

    Notes:
        - **Nothing here stages, commits or moves HEAD.** ``PLAN.md`` is never written, so the approval stays.
        - Only a task the journal holds as handed off is recorded as integrated: a blocked task is applied and stays
          blocked, and a task already integrated is applied again without a record.
    """

    APPENDED_EVENT: ClassVar[str] = "{task} added {path}, appended to its files"
    CONFLICT_EVENT: ClassVar[str] = "{task} conflicted on {paths}, resolved by the integrator"
    FORWARD_EVENT: ClassVar[str] = "{task} changed {path} of {owner}, sent to its owner"
    GIVEN_EVENT: ClassVar[str] = "{path} was given to {task}, its claim proved"
    GRAPH_EVENT: ClassVar[str] = (
        "{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph"
    )
    TESTS_AGENT: ClassVar[str] = "test-writer"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        tasks: List[PlanTask],
        recorder: JournalRecorder,
        progress: TicketProgressFile,
        adapter: AiToolAdapter,
        config: Optional[HarnessConfig] = None,
        journal: Optional[CallJournal] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the integration.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            tasks (List[PlanTask]): Every task of the plan.
            recorder (JournalRecorder): The journal of the run.
            progress (TicketProgressFile): The progress file.
            adapter (AiToolAdapter): The adapter that runs the integrator.
            config (Optional[HarnessConfig]): The validated ``harness.yaml``, read when needed by default.
            journal (Optional[CallJournal]): The journal of the calls, the project's by default.
            throttle (Optional[MachineThrottle]): The throttle, built from the configuration by default.
            credit (Optional[CreditCheck]): The credit check, built from the configuration by default.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket_id = ticket_id
        self.tasks = tasks
        self.recorder = recorder
        self.progress = progress
        self.adapter = adapter
        self.config = config
        self.journal = journal
        self.throttle = throttle
        self.credit = credit
        self.ownership: Dict[str, List[str]] = {task.id: list(task.files) for task in tasks}
        self.handoffs = HandoffFile(root, ticket_id)
        self.git = GitProcess()
        self.graphs = CodeGraphPath()
        self.documents = TicketDocumentGuard(ticket_id)
        self.forwarded: List[ForwardedChange] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _state(self, task_id: str) -> Optional[JournalTaskState]:
        """Read the state of a task in the journal.

        Args:
            task_id (str): The id of the task.

        Returns:
            Optional[JournalTaskState]: The state, or ``None`` when the journal does not hold the task.
        """
        journal = self.recorder.journal()
        if journal is None:
            self.logger.warning("The run of %s has no journal.", self.ticket_id)
            return None
        return next((task.state for task in journal.tasks if task.id == task_id), None)

    def _record(self, task_id: str) -> None:
        """Record a task as integrated when the journal holds it as handed off.

        Args:
            task_id (str): The id of the task.
        """
        if self._state(task_id) == JournalTaskState.HANDED_OFF:
            self.recorder.task_integrated(task_id)
            self.logger.info("Recorded the task %s as integrated.", task_id)
        else:
            self.logger.debug("The task %s is not handed off, so it is not recorded.", task_id)

    def _own(self, task_id: str, path: str) -> None:
        """Add a file, once, to the files of a task and to the own files of the journal.

        Args:
            task_id (str): The id of the task.
            path (str): The path of the file.
        """
        owned = self.ownership.setdefault(task_id, [])
        if path not in owned:
            owned.append(path)
        journal = self.recorder.journal()
        if journal is not None and path not in journal.own_files:
            self.recorder.save(journal.model_copy(update={"own_files": [*journal.own_files, path]}))
        self.logger.debug("The file %s is one of %s.", path, task_id)

    def _append(self, appended: List[ListEntry]) -> None:
        """Add the appended files to the ownership, the journal and the events.

        Args:
            appended (List[ListEntry]): The new files of each task.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no task of an appended file.
            SETicketRunDocumentClaimed: When a task would be given a document of the ticket.
        """
        for task_id, paths in ((entry.key, entry.values) for entry in appended):
            self.documents.check(self._task(task_id), paths)
            for path in paths:
                self._own(task_id, path)
                self.progress.add_event(self.APPENDED_EVENT.format(task=task_id, path=path))
                self.logger.info("Appended %s to the files of %s.", path, task_id)

    def _protected(self) -> List[str]:
        """List the files of the test-writer tasks, which no hand-off may delete or move.

        Returns:
            List[str]: Every file of those tasks, in plan order.
        """
        return [path for task in self.tasks if task.agent == self.TESTS_AGENT for path in task.files]

    def _escape(self, name: str) -> str:
        """Escape the glob characters of a file name, so that ``--include`` matches it literally.

        Args:
            name (str): The path of a file.

        Returns:
            str: The path with a backslash before each backslash, ``*``, ``?`` and ``[``.
        """
        return "".join(f"\\{character}" if character in "\\*?[" else character for character in name)

    def _task(self, task_id: str) -> PlanTask:
        """Find a task of the plan.

        Args:
            task_id (str): The id of the task.

        Returns:
            PlanTask: The task.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no such task.
        """
        for task in self.tasks:
            if task.id == task_id:
                return task
        self.logger.error("The plan of %s holds no task %s.", self.ticket_id, task_id)
        raise SETicketRunConflictUnresolved(
            f"The plan of {self.ticket_id} holds no task {task_id}.",
            "Run the ticket again.",
        )

    def _config(self) -> HarnessConfig:
        """Take the configuration given, or read ``harness.yaml`` of the main checkout.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SETicketRunConflictUnresolved: When ``harness.yaml`` cannot be used.
        """
        if self.config is not None:
            self.logger.debug("Using the configuration given.")
            return self.config
        try:
            config = HarnessConfigFile().load(self.root / self.CONFIG_FILE)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SETicketRunConflictUnresolved(
                f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action
            ) from error
        self.logger.debug("Read %s for the integrator.", self.CONFIG_FILE)
        return config

    async def _head(self) -> str:
        """Read HEAD of the main checkout.

        Returns:
            str: The commit.
        """
        return (await self.git.call(["rev-parse", "HEAD"], self.root)).strip()

    async def _apply_rest(self, task_id: str, owners: Dict[str, str], paths: str, forwarded: List[str]) -> None:
        """Apply the part of a conflicting patch that the integrator was not asked to resolve.

        Args:
            task_id (str): The task whose patch conflicted.
            owners (Dict[str, str]): The task that owns each conflicting path.
            paths (str): The conflicting paths, for the messages.
            forwarded (List[str]): The files of the patch sent to their owners, never applied.

        Raises:
            SETicketRunConflictUnresolved: When the remaining part does not apply, the hand-off being kept.
        """
        handoff = await self.handoffs.load(task_id)
        rest = [name for name in handoff.files if name not in owners and name not in forwarded]
        if not rest:
            self.logger.debug("The patch of %s has no file besides the conflicting ones.", task_id)
            return
        patch = str(await self.handoffs.patch_path(task_id))
        limits = [f"--include={self._escape(name)}" for name in rest]
        try:
            await self.git.call(["apply", "--check", "--binary", *limits, patch], self.root)
            await self.git.call(["apply", "--binary", *limits, patch], self.root)
        except SEGitError as error:
            self.logger.error("The rest of the patch of %s does not apply (%s).", task_id, type(error).__name__)
            raise SETicketRunConflictUnresolved(
                f"The files of {task_id} beside {paths} do not apply.",
                "Resolve the conflict by hand, then run the ticket again.",
            ) from error
        self.logger.info("Applied %d more files of the patch of %s.", len(rest), task_id)

    async def _ask(self, task_id: str, brief: str, config: HarnessConfig) -> None:
        """Ask the integrator once, in the main checkout.

        Args:
            task_id (str): The task whose patch conflicts.
            brief (str): The instruction of the integrator.
            config (HarnessConfig): The validated ``harness.yaml``.

        Raises:
            SERoutingError: When the integrator cannot be routed to a tool.
            SEAgentRunError: When the run fails, does not end done or its answer is refused.
        """
        call = OneShotAgentFactory(
            AgentKind.INTEGRATOR,
            task_id,
            brief,
            IntegratorAnswer,
            config,
            self.root,
            folder=self.root,
            ticket=self.ticket_id,
            routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR),
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        await call.execute()
        self.logger.debug("The integrator of %s answered.", task_id)

    async def _resolve(self, task_id: str, owners: Dict[str, str], forwarded: List[str]) -> None:
        """Run the integrator on a patch that does not apply, in the main checkout.

        Args:
            task_id (str): The task whose patch conflicts.
            owners (Dict[str, str]): The task that owns each conflicting path.
            forwarded (List[str]): The files of the patch sent to their owners.

        Raises:
            SETicketRunConflictUnresolved: When the agent fails, does not end done or moves HEAD, or
                ``harness.yaml`` cannot be used.
        """
        task = self._task(task_id)
        paths = ", ".join(owners)
        patch = str(await self.handoffs.patch_path(task_id))
        brief = WorkerPrompt().integrator(self.ticket_id, task, patch, owners)
        config = self._config()
        cause = f"The integrator did not resolve the conflict of {task_id} on {paths}."
        action = "Resolve the conflict by hand, then run the ticket again."
        guard = AsyncCallGuard(
            SETicketRunConflictUnresolved, cause=cause, action=action, mapped=(SEAgentRunError, SERoutingError)
        )
        before = await self._head()
        await guard(self._ask)(task_id, brief, config)
        if await self._head() != before:
            self.logger.error("The integrator of %s moved HEAD.", task_id)
            raise SETicketRunConflictUnresolved(cause, action)
        await self._apply_rest(task_id, owners, paths, forwarded)
        await self.handoffs.remove(task_id)
        self._record(task_id)
        self.progress.add_event(self.CONFLICT_EVENT.format(task=task_id, paths=paths))
        self.logger.info("The integrator resolved the conflict of %s.", task_id)

    async def _settle(self, result: IntegrationResult, refused: Dict[str, HandoffRefusal]) -> None:
        """Record what one call of the engine did.

        Args:
            result (IntegrationResult): The result of the engine.
            refused (Dict[str, HandoffRefusal]): The refusal of each task so far, completed here.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no task of an appended file.
            SETicketRunDocumentClaimed: When a task would be given a document of the ticket.
        """
        for task_id in result.integrated:
            self._record(task_id)
        self._append(result.appended)
        for change in result.forwarded:
            self.forwarded.append(change)
            self.progress.add_event(self.FORWARD_EVENT.format(task=change.task, path=change.file, owner=change.owner))
            self.logger.info("Forwarded the change of %s to %s to %s.", change.task, change.file, change.owner)
        for task_id, files in ((entry.key, entry.values) for entry in result.refused):
            refused[task_id] = HandoffRefusal(task=task_id, files=files)
            await self.handoffs.remove(task_id)
            self.logger.warning("Refused the hand-off of %s, it breaks the ownership rules.", task_id)

    async def _refuse_graphs(self, task_ids: List[str], refused: Dict[str, HandoffRefusal]) -> List[str]:
        """Refuse the hand-offs that hold a code graph.

        Args:
            task_ids (List[str]): The pending tasks.
            refused (Dict[str, HandoffRefusal]): The refusal of each task so far, completed here.

        Returns:
            List[str]: The tasks left, in order.
        """
        kept: List[str] = []
        for task_id in task_ids:
            try:
                files = (await self.handoffs.load(task_id)).files
            except SEHandoffMissingError:
                self.logger.debug("The task %s has no hand-off to check for code graphs.", task_id)
                kept.append(task_id)
                continue
            paths = self.graphs.graph_paths(files)
            if not paths:
                kept.append(task_id)
                continue
            refused[task_id] = HandoffRefusal(task=task_id, files=paths)
            await self.handoffs.remove(task_id)
            self.progress.add_event(self.GRAPH_EVENT.format(task=task_id, paths=", ".join(paths)))
            self.logger.warning("Refused the hand-off of %s, it holds %d code graph paths.", task_id, len(paths))
        return kept

    ############################
    # Publicly Exposed Methods #
    ############################

    def give(self, task_id: str, path: str) -> None:
        """Give a file to a task, its claim proved, as one of the task's and of the ticket's own files.

        Args:
            task_id (str): The id of the task.
            path (str): The path of the file.

        Raises:
            SETicketRunConflictUnresolved: When the plan holds no such task.
            SETicketRunDocumentClaimed: When the task would be given a document of the ticket.
        """
        self.documents.check(self._task(task_id), [path])
        self._own(task_id, path)
        self.progress.add_event(self.GIVEN_EVENT.format(path=path, task=task_id))
        self.logger.info("Gave %s to %s.", path, task_id)

    def take_forwarded(self) -> List[ForwardedChange]:
        """Take the forwarded changes collected so far.

        Returns:
            List[ForwardedChange]: The changes, in order, no longer held by ``forwarded``.
        """
        taken, self.forwarded = self.forwarded, []
        self.logger.debug("Took %d forwarded changes.", len(taken))
        return taken

    async def integrate(self, task_ids: List[str]) -> List[HandoffRefusal]:
        """Integrate the pending hand-offs in the order given.

        Args:
            task_ids (List[str]): The tasks to integrate, in order.

        Returns:
            List[HandoffRefusal]: The refusal of each refused task, with the files that had it refused.

        Raises:
            SETicketRunConflictUnresolved: When the integrator does not end done or moves HEAD, or ``harness.yaml``
                cannot be used.
            SETicketRunDocumentClaimed: When an adoption would give a task a document of the ticket.
        """
        refused: Dict[str, HandoffRefusal] = {}
        pending = await self._refuse_graphs(task_ids, refused)
        protected = self._protected()
        while pending:
            result = await self.handoffs.integrate(pending, self.ownership, protected)
            await self._settle(result, refused)
            if result.conflict_task is None:
                break
            self.logger.warning("The patch of %s conflicts, the integrator runs.", result.conflict_task)
            aside = [change.file for change in result.forwarded if change.task == result.conflict_task]
            owners = {entry.key: entry.value for entry in result.conflict_owners}
            await self._resolve(result.conflict_task, owners, aside)
            pending = list(result.pending)
        self.logger.info("Integrated %d tasks, %d refused.", len(task_ids) - len(refused), len(refused))
        return list(refused.values())
