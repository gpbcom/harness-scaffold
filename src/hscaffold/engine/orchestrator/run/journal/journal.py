from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, Dict, List, NoReturn, Optional, Sequence

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalMissing,
    SEJournalPlanInvalid,
    SEJournalTaskIntegrated,
    SEJournalTransitionRefused,
    SEJournalUnknownTask,
)
from hscaffold.engine.orchestrator.run.journal.resume.plan_digest import JournalPlanDigest
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.engine.orchestrator.run.journal.state_file import JournalStateFile
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.exception import SEInvalidRunJournalException
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.journal.task.exception import SEInvalidJournalTaskException
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class JournalRecorder:
    """Records the state, the timestamps and the hand-off of each task as a run goes (REQ-T06-05, UC-F5-11).

    Attributes:
        git_dir (Path): The git folder that holds the journal.
        ticket (str): The ticket of the run.
        clock (Callable[[], datetime]): The clock that stamps the transitions, in UTC.
        state_file (JournalStateFile): The reader and atomic writer of the journal.
        planner (JournalResumePlanner): The planner that checks the plan and the waves left.
        plan_digest (JournalPlanDigest): The digest calculator of the plan.
        logger (Logger): The logger of the recorder.

    Notes:
        - Each transition reads the journal from disk,
          changes it and saves it atomically before it returns.
        - **A killed run loses at most the task being integrated.**
    """

    def __init__(
        self,
        git_dir: Path,
        ticket: str,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the recorder.

        Args:
            git_dir (Path): The git folder that holds the journal.
            ticket (str): The ticket of the run.
            clock (Optional[Callable[[], datetime]]): The clock to use, the current time in UTC when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.git_dir = git_dir
        self.ticket = ticket
        self.clock = clock if clock else self._utc_now
        self.state_file = JournalStateFile()
        self.planner = JournalResumePlanner()
        self.plan_digest = JournalPlanDigest()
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

    def _stamp(self) -> str:
        """Read the clock and write its value in UTC as ISO 8601.

        Returns:
            str: The time of the clock, converted to UTC.
        """
        return self.clock().astimezone(UTC).isoformat()

    def _build_task(
        self,
        task_id: str,
        digest: str,
        state: JournalTaskState,
        started: Optional[str] = None,
        ended: Optional[str] = None,
        handoff: Optional[str] = None,
    ) -> JournalTask:
        """Build one validated task from kebab-case keys.

        Args:
            task_id (str): The id of the task.
            digest (str): The digest of the task.
            state (JournalTaskState): The state of the task.
            started (Optional[str]): The start time, ISO 8601.
            ended (Optional[str]): The end time, ISO 8601.
            handoff (Optional[str]): The path of the patch.

        Returns:
            JournalTask: The validated task.

        Raises:
            SEJournalTransitionRefused: If the model refuses the task.
        """
        data: Dict[str, JsonValue] = {"id": task_id, "digest": digest, "state": state.value}
        if started is not None:
            data["started"] = started
        if ended is not None:
            data["ended"] = ended
        if handoff is not None:
            data["handoff"] = handoff
        try:
            return JournalTask.model_validate(data)
        except (SEInvalidJournalTaskException, ValidationError) as error:
            self.logger.error("The model refused the task %s: %s.", task_id, type(error).__name__)
            raise SEJournalTransitionRefused(
                f"The task {task_id} cannot take this state: {error}.",
                "Check the state, the times and the hand-off of the transition.",
            ) from error

    def _build_journal(
        self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]], kept: Dict[str, JournalTask]
    ) -> RunJournal:
        """Build a journal for a plan, keeping the given tasks whose digest is unchanged.

        Args:
            own_files (Sequence[str]): The files the ticket owns.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.
            kept (Dict[str, JournalTask]): The tasks of an earlier journal, by id.

        Returns:
            RunJournal: The validated journal.

        Raises:
            SEJournalPlanInvalid: If the plan or the own files are invalid.
        """
        digests = self.plan_digest.task_digests(tasks)
        entries: List[JsonValue] = []
        for task_id, digest in digests.items():
            old = kept.get(task_id)
            if old is not None and old.digest == digest:
                task = old
            else:
                task = self._build_task(task_id, digest, JournalTaskState.PENDING)
            entries.append(task.model_dump(mode="json", by_alias=True, exclude_none=True))
        data: Dict[str, JsonValue] = {
            "ticket": self.ticket,
            "plan-digest": self.plan_digest.plan_digest(tasks),
            "own-files": list(own_files),
            "tasks": entries,
        }
        try:
            return RunJournal.model_validate(data)
        except (SEInvalidRunJournalException, SEInvalidJournalTaskException, ValidationError) as error:
            self.logger.error("The model refused the journal of %s: %s.", self.ticket, type(error).__name__)
            raise SEJournalPlanInvalid(
                f"The journal of {self.ticket} cannot be built: {error}.",
                "Check the own files and the tasks of the plan.",
            ) from error

    def _load(self, task_id: str) -> RunJournal:
        """Read the journal for a transition.

        Args:
            task_id (str): The id of the task of the transition.

        Returns:
            RunJournal: The journal on disk.

        Raises:
            SEJournalMissing: If there is no journal yet.
        """
        journal = self.state_file.read(self.git_dir, self.ticket)
        if journal is None:
            self.logger.error("There is no journal of %s for the task %s.", self.ticket, task_id)
            raise SEJournalMissing(
                f"There is no journal of {self.ticket} to record the task {task_id}.",
                "Begin the run before recording a task.",
            )
        return journal

    def _find(self, journal: RunJournal, task_id: str) -> JournalTask:
        """Find a task of the journal.

        Args:
            journal (RunJournal): The journal of the run.
            task_id (str): The id of the task.

        Returns:
            JournalTask: The task.

        Raises:
            SEJournalUnknownTask: If the id is not in the journal.
        """
        task = journal.task(task_id)
        if task is None:
            self.logger.error("The task %s is not in the journal of %s.", task_id, self.ticket)
            raise SEJournalUnknownTask(
                f"The task {task_id} is not in the journal of {self.ticket}.",
                "Use an id of the approved plan.",
            )
        return task

    def _refuse_integrated(self, task: JournalTask) -> None:
        """Refuse a start or an end of an integrated task.

        Args:
            task (JournalTask): The task.

        Raises:
            SEJournalTaskIntegrated: If the task is integrated.
        """
        if task.state == JournalTaskState.INTEGRATED:
            self.logger.error("The task %s is already integrated.", task.id)
            raise SEJournalTaskIntegrated(
                f"The task {task.id} is already integrated.",
                "Leave an integrated task alone.",
            )

    def _refuse(self, task: JournalTask, reason: str) -> NoReturn:
        """Log and raise the refusal of a transition.

        Args:
            task (JournalTask): The task.
            reason (str): The reason of the refusal.

        Raises:
            SEJournalTransitionRefused: Always.
        """
        self.logger.error("The transition of the task %s is refused: %s", task.id, reason)
        raise SEJournalTransitionRefused(
            f"The task {task.id} is {task.state.value}. "  # noqa: E501
            f"{reason}",
            "Follow the order start, end, integrate.",
        )

    def _commit(self, journal: RunJournal, task: JournalTask) -> RunJournal:
        """Replace a task, save the journal and log the transition.

        Args:
            journal (RunJournal): The journal of the run.
            task (JournalTask): The new task.

        Returns:
            RunJournal: The saved journal.
        """
        updated = journal.with_task(task)
        self.state_file.save(updated, self.git_dir)
        self.logger.info("Recorded the task %s of %s as %s.", task.id, self.ticket, task.state.value)
        return updated

    ############################
    # Publicly Exposed Methods #
    ############################

    def journal(self) -> Optional[RunJournal]:
        """Read the journal on disk.

        Returns:
            Optional[RunJournal]: The journal, or ``None`` when there is none.

        Raises:
            SEJournalUnreadable: If the journal cannot be read.
        """
        return self.state_file.read(self.git_dir, self.ticket)

    def begin(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal:
        """Create the journal of a run, or check the plan against the one that exists.

        Args:
            own_files (Sequence[str]): The files the ticket owns.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            RunJournal: The journal.

        Raises:
            SEJournalPlanChanged: If the plan differs from the journal's.
            SEJournalPlanInvalid: If the plan is invalid.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        existing = self.state_file.read(self.git_dir, self.ticket)
        if existing is not None:
            self.planner.check_plan(existing, tasks)
            self.logger.debug("The journal of %s matches the plan.", self.ticket)
            return existing
        created = self._build_journal(own_files, tasks, {})
        self.state_file.save(created, self.git_dir)
        self.logger.info("Created the journal of %s with %d tasks.", self.ticket, len(created.tasks))
        return created

    def adopt_plan(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal:
        """Adopt a plan the person has approved again.

        Args:
            own_files (Sequence[str]): The files the ticket owns.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.

        Returns:
            RunJournal: The saved journal.

        Raises:
            SEJournalPlanInvalid: If the plan is invalid.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        existing = self.state_file.read(self.git_dir, self.ticket)
        kept = {task.id: task for task in existing.tasks} if existing is not None else {}
        adopted = self._build_journal(own_files, tasks, kept)
        self.state_file.save(adopted, self.git_dir)
        self.logger.info("Adopted the plan of %s with %d tasks.", self.ticket, len(adopted.tasks))
        return adopted

    def task_started(self, task_id: str) -> RunJournal:
        """Record the start of a task.

        Args:
            task_id (str): The id of the task.

        Returns:
            RunJournal: The saved journal.

        Raises:
            SEJournalMissing: If there is no journal.
            SEJournalUnknownTask: If the id is not in the journal.
            SEJournalTaskIntegrated: If the task is integrated.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        journal = self._load(task_id)
        task = self._find(journal, task_id)
        self._refuse_integrated(task)
        self.logger.debug("Starting the task %s from %s.", task_id, task.state.value)
        started = self._build_task(task.id, task.digest, JournalTaskState.RUNNING, started=self._stamp())
        return self._commit(journal, started)

    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal:
        """Record the end of a running task.

        Args:
            task_id (str): The id of the task.
            state (JournalTaskState): ``handed-off``, ``blocked`` or ``failed``.
            handoff (Optional[str]): The path of the patch, required when handed off.

        Returns:
            RunJournal: The saved journal.

        Raises:
            SEJournalMissing: If there is no journal.
            SEJournalUnknownTask: If the id is not in the journal.
            SEJournalTaskIntegrated: If the task is integrated.
            SEJournalTransitionRefused: If the transition is not allowed.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        journal = self._load(task_id)
        task = self._find(journal, task_id)
        self._refuse_integrated(task)
        if task.state != JournalTaskState.RUNNING:
            self._refuse(task, "Only a running task can end.")
        match state:
            case JournalTaskState.HANDED_OFF:
                if not handoff:
                    self._refuse(task, "A handed-off task needs its hand-off.")
            case JournalTaskState.BLOCKED | JournalTaskState.FAILED:
                self.logger.debug("The task %s ends as %s.", task_id, state.value)
            case _:
                self._refuse(task, f"A task cannot end as {state.value}.")
        ended = self._build_task(
            task.id,
            task.digest,
            state,
            started=task.started.isoformat() if task.started else None,
            ended=self._stamp(),
            handoff=handoff,
        )
        return self._commit(journal, ended)

    def task_integrated(self, task_id: str) -> RunJournal:
        """Record the integration of a handed-off task.

        Args:
            task_id (str): The id of the task.

        Returns:
            RunJournal: The journal, saved unless the task was already integrated.

        Raises:
            SEJournalMissing: If there is no journal.
            SEJournalUnknownTask: If the id is not in the journal.
            SEJournalTransitionRefused: If the task is not handed off.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        journal = self._load(task_id)
        task = self._find(journal, task_id)
        match task.state:
            case JournalTaskState.INTEGRATED:
                self.logger.debug("The task %s is already integrated, nothing is written.", task_id)
                return journal
            case JournalTaskState.HANDED_OFF:
                integrated = self._build_task(
                    task.id,
                    task.digest,
                    JournalTaskState.INTEGRATED,
                    started=task.started.isoformat() if task.started else None,
                    ended=task.ended.isoformat() if task.ended else None,
                    handoff=task.handoff,
                )
                return self._commit(journal, integrated)
            case _:
                self._refuse(task, "Only a handed-off task can be integrated.")
