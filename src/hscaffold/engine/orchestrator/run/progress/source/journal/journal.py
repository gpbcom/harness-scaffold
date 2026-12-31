from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.progress.entry.entry import ProgressEntryReader
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.source.source import ProgressSource
from hscaffold.engine.orchestrator.run.progress.timeline.timeline import RunTimeline
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.status import RunStatus


class JournalProgressSource(ProgressSource):
    """The progress source of a run's journal (REQ-T06-06, REQ-T06-29).

    Attributes:
        HANDED_OFF_TEXT (ClassVar[str]): The result of a task that handed off a patch.
        WAITING_TEXT (ClassVar[str]): What a task that neither runs, failed nor waits for credit does.
        FAILED_TEXT (ClassVar[str]): What a failed task does.
        NONE_TEXT (ClassVar[str]): The tier and the result when not known.
        PATCH_FILE_PREFIX (ClassVar[str]): The start of the line that opens each file of a patch.
        recorder (JournalRecorder): The recorder of the run's journal.
        title (str): The title of the ticket.
        tasks (Sequence[PlanTask]): The tasks of the plan, in plan order.
        waves (Sequence[Sequence[PlanTask]]): The waves of the plan.
        config (OrchestratorConfig): The configuration of the orchestrator.
        timeline (RunTimeline): Judges the state of the run.
        reader (ProgressEntryReader): Reads the files that may disappear.
        now (Callable[[], datetime]): The clock, in UTC.
        merged (bool): Whether the pull request of the ticket is merged, set by the watch before each round.
        logger (Logger): The logger of the source.

    Notes:
        - It reads only the journal and its files, and costs no model call.
        - A waiting agent shows its credit wait, with its provider and why, when the journal holds one.
        - **The evidence never holds a last row time**, so that an agent inside a long tool call is never shown silent.
    """

    HANDED_OFF_TEXT: ClassVar[str] = "{count} files handed off"
    WAITING_TEXT: ClassVar[str] = "waiting"
    FAILED_TEXT: ClassVar[str] = "failed"
    NONE_TEXT: ClassVar[str] = "-"
    PATCH_FILE_PREFIX: ClassVar[str] = "diff --git "

    def __init__(
        self,
        recorder: JournalRecorder,
        title: str,
        tasks: Sequence[PlanTask],
        waves: Sequence[Sequence[PlanTask]],
        config: Optional[OrchestratorConfig] = None,
        timeline: Optional[RunTimeline] = None,
        reader: Optional[ProgressEntryReader] = None,
        now: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the source.

        Args:
            recorder (JournalRecorder): The recorder of the run's journal.
            title (str): The title of the ticket.
            tasks (Sequence[PlanTask]): The tasks of the plan, in plan order.
            waves (Sequence[Sequence[PlanTask]]): The waves of the plan.
            config (Optional[OrchestratorConfig]): The configuration, the default one when ``None``.
            timeline (Optional[RunTimeline]): Judges the state of the run, a new one when ``None``.
            reader (Optional[ProgressEntryReader]): Reads the files, a new one when ``None``.
            now (Optional[Callable[[], datetime]]): The clock, the current time in UTC when ``None``.
            logger (Optional[Logger]): The logger of the source.
        """
        self.recorder = recorder
        self.title = title
        self.tasks = tasks
        self.waves = waves
        self.config = config if config else OrchestratorConfig()
        self.timeline = timeline if timeline else RunTimeline()
        self.reader = reader if reader else ProgressEntryReader()
        self.now = now if now else self._utc_now
        self.merged = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _utc_now(self) -> datetime:
        """Return the current time in UTC.

        Returns:
            datetime: The current time, timezone-aware.
        """
        return datetime.now(UTC)

    def _unreadable(self) -> SEProgressSourceError:
        """Build the refusal of a journal that cannot be read.

        Returns:
            SEProgressSourceError: The exception to raise.
        """
        location = self.recorder.location()
        self.logger.debug("Refusing the journal %s.", location)
        return SEProgressSourceError(
            f"Cannot read the journal {location}.",
            "Check that the run of the ticket has begun and that its journal is valid.",
        )

    def _journal(self) -> RunJournal:
        """Read the journal of the run.

        Returns:
            RunJournal: The journal on disk.

        Raises:
            SEProgressSourceError: When the journal is missing, unreadable or gone.
        """
        journal = self.reader.read(str(self.recorder.location()), self.recorder.journal)
        if journal is None:
            self.logger.error("The journal of %s is missing, unreadable or gone.", self.recorder.ticket)
            raise self._unreadable()
        self.logger.debug("Read the journal of %s.", journal.ticket)
        return journal

    def _status(self, journal: RunJournal) -> RunStatus:
        """Judge the state of the run of a journal.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            RunStatus: The status of the run.

        Raises:
            SEProgressSourceError: When the journal is gone.
        """
        changed_at = self.reader.modified_at(self.recorder.location())
        if changed_at is None:
            self.logger.error("The journal of %s is missing, unreadable or gone.", self.recorder.ticket)
            raise self._unreadable()
        self.logger.debug("Judging the run of %s.", journal.ticket)
        return self.timeline.state(journal, changed_at, self.now(), self.config.stall_after_s, self.merged)

    def _wave(self, journal: RunJournal) -> int:
        """Find the wave being run.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            int: The first wave with a task not integrated, from 1, the last wave when all are integrated.
        """
        integrated = set(journal.integrated_ids())
        for number, wave in enumerate(self.waves, start=1):
            if any(task.id not in integrated for task in wave):
                self.logger.debug("The run of %s is in wave %d.", journal.ticket, number)
                return number
        self.logger.debug("Every wave of %s is integrated.", journal.ticket)
        return max(1, len(self.waves))

    def _open_tasks(self, journal: RunJournal, wave: int) -> List[PlanTask]:
        """List the tasks of a wave that are not integrated.

        Args:
            journal (RunJournal): The journal of the run.
            wave (int): The wave, from 1.

        Returns:
            List[PlanTask]: The tasks, in plan order.
        """
        members = {task.id for task in self.waves[wave - 1]} if self.waves else set()
        open_ids = members - set(journal.integrated_ids())
        self.logger.debug("Wave %d has %d open tasks.", wave, len(open_ids))
        return [task for task in self.tasks if task.id in open_ids]

    def _state(self, journal: RunJournal, task_id: str) -> JournalTaskState:
        """Give the state of a task.

        Args:
            journal (RunJournal): The journal of the run.
            task_id (str): The id of the task.

        Returns:
            JournalTaskState: The state the journal holds, pending when it does not hold the task.
        """
        entry = journal.task(task_id)
        state = entry.state if entry else JournalTaskState.PENDING
        self.logger.debug("The task %s is %s.", task_id, state.value)
        return state

    def _result(self, journal: RunJournal, task_id: str) -> str:
        """Tell how many files the patch of a task holds.

        Args:
            journal (RunJournal): The journal of the run.
            task_id (str): The id of the task.

        Returns:
            str: The count of files handed off, ``-`` when there is no patch or it cannot be read.
        """
        entry = journal.task(task_id)
        if entry is None or entry.handoff is None:
            self.logger.debug("The task %s has no patch.", task_id)
            return self.NONE_TEXT
        path: Path = self.recorder.location().parent / entry.handoff
        try:
            patch = self.reader.text(path)
        except UnicodeDecodeError as error:
            self.logger.warning("Left out the patch %s: %s.", path, type(error).__name__)
            return self.NONE_TEXT
        if patch is None:
            self.logger.debug("The patch of the task %s is gone.", task_id)
            return self.NONE_TEXT
        count = sum(1 for line in patch.splitlines() if line.startswith(self.PATCH_FILE_PREFIX))
        self.logger.debug("The task %s handed off %d files.", task_id, count)
        return self.HANDED_OFF_TEXT.format(count=count)

    def _line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine:
        """Build the line of the agent of a task.

        Args:
            journal (RunJournal): The journal of the run.
            task (PlanTask): The task.

        Returns:
            ProgressAgentLine: The line of the agent.
        """
        match self._state(journal, task.id):
            case JournalTaskState.RUNNING:
                line_state, doing = AgentLineState.RUNNING, task.title
            case JournalTaskState.FAILED:
                line_state, doing = AgentLineState.FAILED, self.FAILED_TEXT
            case _:
                line_state, doing = AgentLineState.WAITING, self.WAITING_TEXT
                entry = journal.task(task.id)
                if entry and entry.credit_wait:
                    doing = entry.credit_wait.summary
                    self.logger.debug("The agent of the task %s shows its credit wait.", task.id)
        self.logger.debug("The agent of the task %s is %s.", task.id, line_state.value)
        return ProgressAgentLine(
            task_id=task.id,
            agent=task.agent,
            tier=self.NONE_TEXT,
            state=line_state,
            doing=doing,
            result=self._result(journal, task.id),
        )

    def _elapsed_s(self, journal: RunJournal) -> Optional[float]:
        """Add up how long the run has been going, its stops left out.

        Args:
            journal (RunJournal): The journal of the run.

        Returns:
            Optional[float]: The seconds, ``None`` when no start time is known.
        """
        resumes = [event.time for event in journal.events if event.kind in RunTimeline.RESUME_KINDS]
        times = resumes[:1] + [task.started for task in journal.tasks if task.started is not None]
        if not times:
            self.logger.debug("The run of %s has not started.", journal.ticket)
            return None
        now = self.now()
        elapsed_s = max(0.0, (now - min(times)).total_seconds() - self.timeline.stopped_s(journal, now))
        self.logger.debug("The run of %s has lasted %.0f s.", journal.ticket, elapsed_s)
        return elapsed_s

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> RunSnapshot:
        """Read the run as the journal says now.

        Returns:
            RunSnapshot: The run, its waves, the agents of the current wave and its integrated tasks.

        Raises:
            SEProgressSourceError: When the journal is missing, unreadable or gone.
        """
        journal = self._journal()
        wave = self._wave(journal)
        snapshot = RunSnapshot(
            ticket_id=self.recorder.ticket,
            title=self.title,
            wave=wave,
            waves=max(1, len(self.waves)),
            elapsed_s=self._elapsed_s(journal),
            agents=[self._line(journal, task) for task in self._open_tasks(journal, wave)],
            integrated=len(journal.integrated_ids()),
            tasks=len(journal.tasks),
        )
        self.logger.info("Read the progress of %s: wave %d of %d.", snapshot.ticket_id, wave, snapshot.waves)
        return snapshot

    def evidence(self) -> RunEvidence:
        """Read what the journal says of each agent of the run.

        Returns:
            RunEvidence: Whether the run is live, and whether each agent of the current wave failed.

        Raises:
            SEProgressSourceError: When the journal is missing, unreadable or gone.
        """
        journal = self._journal()
        live = self._status(journal).state in (RunWatchState.LIVE, RunWatchState.STALLED)
        agents = [
            AgentEvidence(task_id=task.id, failed=self._state(journal, task.id) == JournalTaskState.FAILED)
            for task in self._open_tasks(journal, self._wave(journal))
        ]
        self.logger.info("Read the evidence of %d agents of %s.", len(agents), journal.ticket)
        return RunEvidence(live=live, agents=agents)

    def status(self) -> RunStatus:
        """Tell the state of the run for the watch.

        Returns:
            RunStatus: The status of the run.

        Raises:
            SEProgressSourceError: When the journal is missing, unreadable or gone.
        """
        status = self._status(self._journal())
        self.logger.info("Read the status of %s: %s.", status.ticket_id, status.state.value)
        return status
