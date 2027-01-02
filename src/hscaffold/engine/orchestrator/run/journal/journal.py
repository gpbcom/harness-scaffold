from __future__ import annotations

# Standard library imports
import json
import os
import tempfile
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, NoReturn, Optional, Sequence

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalMissing,
    SEJournalPlanInvalid,
    SEJournalTaskIntegrated,
    SEJournalTransitionRefused,
    SEJournalUnknownTask,
    SEJournalUnreadable,
    SEJournalUnwritable,
)
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.engine.orchestrator.run.journal.event.exception import SEInvalidJournalEventException
from hscaffold.model.engine.orchestrator.run.journal.exception import SEInvalidRunJournalException
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.journal.task.exception import SEInvalidJournalTaskException
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping


class JournalRecorder:
    """The journal of a ticket's run, ``state.json``: the state, times and hand-off of each task (REQ-T06-05, UC-F5-11).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the journal file.
        FOLDER_NAME (ClassVar[str]): The folder of the journals, in the Git directory.
        TEMPORARY_PREFIX (ClassVar[str]): The start of the name of a temporary file.
        TEMPORARY_SUFFIX (ClassVar[str]): The end of the name of a temporary file.
        git_dir (Path): The git folder that holds the journal.
        ticket (str): The ticket of the run.
        clock (Callable[[], datetime]): The clock that stamps the transitions, in UTC.
        planner (JournalResumePlanner): The planner that digests and checks the plan, and lists the waves left.
        logger (Logger): The logger of the recorder.

    Notes:
        - Each transition reads the journal from disk,
          changes it and saves it atomically before it returns.
        - **A killed run loses at most the task being integrated.**
        - The journal also holds the events of the run (E-F5-03), kept through every transition and adoption.
        - **The reason of an event is never logged.**
        - A plan approved again keeps an integrated task whose definition is unchanged (REQ-T06-30).
        - The write goes through a temporary file and a rename, so a reader never sees a half-written journal.
        - **No content of the journal is ever logged**, only paths, ids, states and type names.
        - An ended task holds what shaped its agent (REQ-T06-27), and a task started again holds none.
        - A task not running may hold the credit wait of its agent (REQ-T06-09),
          which a start or an end of the task clears.
    """

    FILE_NAME: ClassVar[str] = "state.json"
    FOLDER_NAME: ClassVar[str] = "hscaffold"
    TEMPORARY_PREFIX: ClassVar[str] = ".state.json."
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"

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
        self.planner = JournalResumePlanner()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_text(self, path: Path) -> str:
        """Read the text of the file as UTF-8.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SEJournalUnreadable: If the path cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEJournalUnreadable(
                f"Cannot read the journal {path}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error

    def _parse_json(self, path: Path, text: str) -> JsonValue:
        """Parse JSON text.

        Args:
            path (Path): The file the text comes from, named in the refusal.
            text (str): The JSON text.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEJournalUnreadable: If the text is not valid JSON.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = json.loads(text)
        except json.JSONDecodeError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEJournalUnreadable(
                f"Cannot parse the journal {path} at line {error.lineno}, column {error.colno}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error
        return data

    def _to_model(self, path: Path, data: JsonValue) -> RunJournal:
        """Validate parsed data as a run journal.

        Args:
            path (Path): The file the data comes from, named in the refusal.
            data (JsonValue): The parsed content of state.json.

        Returns:
            RunJournal: The validated journal.

        Raises:
            SEJournalUnreadable: If the journal or one of its tasks is invalid.
        """
        self.logger.debug("Validating %s.", path)
        try:
            return RunJournal.model_validate(data)
        except (SEInvalidRunJournalException, SEInvalidJournalTaskException) as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SEJournalUnreadable(
                f"The journal {path} is invalid: {error.cause}",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or self.FILE_NAME
            self.logger.error("Refused %s at %s.", path, location)
            raise SEJournalUnreadable(
                f"The journal {path} is invalid at {location}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            ) from error

    def _remove_leftovers(self) -> None:
        """Remove the temporary files that a killed write left in the journal's folder.

        Raises:
            SEJournalUnwritable: If a leftover cannot be removed.
        """
        for leftover in self.leftovers():
            try:
                leftover.unlink(missing_ok=True)
            except OSError as error:
                self.logger.error("Cannot remove %s: %s.", leftover, type(error).__name__)
                raise SEJournalUnwritable(
                    f"Cannot remove the leftover {leftover}.",
                    "Check that you may write to the folder, then run the ticket again.",
                ) from error
            self.logger.debug("Removed the leftover %s.", leftover)

    def _write_atomically(self, target: Path, payload: bytes) -> None:
        """Write bytes to a temporary file of the target's folder, then rename it over the target.

        Args:
            target (Path): The file to replace.
            payload (bytes): The bytes to write.

        Raises:
            SEJournalUnwritable: If the folder or the file cannot be written.
        """
        temporary: Optional[str] = None
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary = tempfile.mkstemp(
                dir=target.parent, prefix=self.TEMPORARY_PREFIX, suffix=self.TEMPORARY_SUFFIX
            )
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", target, type(error).__name__)
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)
            raise SEJournalUnwritable(
                f"Cannot write the journal {target}.",
                "Check that the folder can be created and that you may write to it.",
            ) from error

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
        tool: Optional[str] = None,
        definition: Optional[str] = None,
        shaping: Optional[StepShaping] = None,
        credit_wait: Optional[CreditWait] = None,
    ) -> JournalTask:
        """Build one validated task from kebab-case keys.

        Args:
            task_id (str): The id of the task.
            digest (str): The digest of the task.
            state (JournalTaskState): The state of the task.
            started (Optional[str]): The start time, ISO 8601.
            ended (Optional[str]): The end time, ISO 8601.
            handoff (Optional[str]): The path of the patch.
            tool (Optional[str]): The AI coding tool the task last started on.
            definition (Optional[str]): The digest of the task's material fields when it was approved.
            shaping (Optional[StepShaping]): What shaped the agent of the task's last step.
            credit_wait (Optional[CreditWait]): The credit the agent of the task waits for.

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
        if tool is not None:
            data["tool"] = tool
        if definition is not None:
            data["definition"] = definition
        if shaping is not None:
            data["shaping"] = shaping.model_dump(mode="json", by_alias=True, exclude_none=True)
        if credit_wait is not None:
            data["credit-wait"] = credit_wait.model_dump(mode="json", by_alias=True, exclude_none=True)
        self.logger.debug("Building the task %s as %s.", task_id, state.value)
        try:
            return JournalTask.model_validate(data)
        except (SEInvalidJournalTaskException, ValidationError) as error:
            self.logger.error("The model refused the task %s: %s.", task_id, type(error).__name__)
            raise SEJournalTransitionRefused(
                f"The task {task_id} cannot take this state: {error}.",
                "Check the state, the times and the hand-off of the transition.",
            ) from error

    def _build_event(
        self,
        kind: JournalEventKind,
        by: str,
        reason: Optional[str],
        pid: Optional[int],
        task: Optional[str],
        waited_s: Optional[float],
    ) -> JournalEvent:
        """Build one validated event, stamped by the clock.

        Args:
            kind (JournalEventKind): What happened.
            by (str): Who caused the event.
            reason (Optional[str]): Why the event happened.
            pid (Optional[int]): The id of the process the event is about.
            task (Optional[str]): The id of the task the event is about.
            waited_s (Optional[float]): The time the task waited, in seconds.

        Returns:
            JournalEvent: The validated event.

        Raises:
            SEJournalTransitionRefused: If the model refuses the event.
        """
        data: Dict[str, JsonValue] = {
            "time": self._stamp(),
            "kind": kind.value,
            "by": by,
            "reason": reason,
            "pid": pid,
            "task": task,
            "waited-s": waited_s,
        }
        self.logger.debug("Building the %s event of %s.", kind.value, self.ticket)
        try:
            return JournalEvent.model_validate(data)
        except (SEInvalidJournalEventException, ValidationError) as error:
            self.logger.error("The model refused the %s event: %s.", kind.value, type(error).__name__)
            raise SEJournalTransitionRefused(
                f"The {kind.value} event of {self.ticket} cannot be recorded.",
                "Check the author, reason, process id, task and waited time of the event.",
            ) from error

    def _adopt_task(self, task_id: str, digest: str, definition: str, old: Optional[JournalTask]) -> JournalTask:
        """Choose the entry of a plan task, from its earlier one when it may be kept.

        Args:
            task_id (str): The id of the task.
            digest (str): The digest of the task in the plan.
            definition (str): The definition of the task in the plan.
            old (Optional[JournalTask]): The entry of an earlier journal, if there is one.

        Returns:
            JournalTask: The earlier entry, kept or brought up to the plan, or a new pending one.

        Raises:
            SEJournalTransitionRefused: If the model refuses the task.

        Notes:
            - An integrated task is kept when its recorded definition is the plan's, and takes the new digest.
            - A task not integrated is kept when its digest is unchanged, its definition filled in when missing.
        """
        integrated = old is not None and old.state == JournalTaskState.INTEGRATED
        if old is None or (old.definition != definition if integrated else old.digest != digest):
            self.logger.debug("The task %s gets a new pending entry.", task_id)
            return self._build_task(task_id, digest, JournalTaskState.PENDING, definition=definition)
        self.logger.debug("The task %s keeps its earlier entry.", task_id)
        return self._build_task(
            task_id,
            digest,
            old.state,
            started=old.started.isoformat() if old.started else None,
            ended=old.ended.isoformat() if old.ended else None,
            handoff=old.handoff,
            tool=old.tool,
            definition=old.definition or definition,
            shaping=old.shaping,
            credit_wait=old.credit_wait,
        )

    def _build_journal(
        self,
        own_files: Sequence[str],
        tasks: Sequence[Dict[str, JsonValue]],
        kept: Dict[str, JournalTask],
        events: Sequence[JournalEvent],
    ) -> RunJournal:
        """Build a journal for a plan, adopting the given tasks that the plan leaves standing.

        Args:
            own_files (Sequence[str]): The files the ticket owns.
            tasks (Sequence[Dict[str, JsonValue]]): The task objects of the plan.
            kept (Dict[str, JournalTask]): The tasks of an earlier journal, by id.
            events (Sequence[JournalEvent]): The events of an earlier journal, oldest first.

        Returns:
            RunJournal: The validated journal.

        Raises:
            SEJournalPlanInvalid: If the plan or the own files are invalid.
            SEJournalTransitionRefused: If the model refuses a task.
        """
        digests = self.planner.task_digests(tasks)
        entries: List[JsonValue] = []
        for entry, planned in zip(digests, tasks, strict=True):
            task = self._adopt_task(entry.id, entry.digest, self.planner.definition(planned), kept.get(entry.id))
            entries.append(task.model_dump(mode="json", by_alias=True, exclude_none=True))
        data: Dict[str, JsonValue] = {
            "ticket": self.ticket,
            "plan-digest": self.planner.plan_digest(tasks),
            "own-files": list(own_files),
            "tasks": entries,
            "events": [event.model_dump(mode="json", by_alias=True, exclude_none=True) for event in events],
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
        journal = self.journal()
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
        """Refuse a change to an integrated task.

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
        self.save(updated)
        self.logger.info("Recorded the task %s of %s as %s.", task.id, self.ticket, task.state.value)
        return updated

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self) -> Path:
        """Give the place of the ticket's journal.

        Returns:
            Path: The path of state.json in the ticket's folder.
        """
        return self.git_dir / self.FOLDER_NAME / self.ticket / self.FILE_NAME

    def exists(self) -> bool:
        """Tell whether the ticket has a journal.

        Returns:
            bool: ``True`` when state.json exists.
        """
        return self.location().exists()

    def journal(self) -> Optional[RunJournal]:
        """Read the journal on disk, if there is one.

        Returns:
            Optional[RunJournal]: The journal, or ``None`` when its file does not exist.

        Raises:
            SEJournalUnreadable: If the file is unreadable or holds another ticket.
        """
        path = self.location()
        if not path.exists():
            self.logger.debug("No journal at %s.", path)
            return None
        journal = self.parse(path)
        if journal.ticket != self.ticket:
            self.logger.error("The journal %s holds another ticket.", path)
            raise SEJournalUnreadable(
                f"The journal {path} holds another ticket than {self.ticket}.",
                f"Restore {path} from a backup, or remove it and start the ticket again.",
            )
        return journal

    def parse(self, path: Path) -> RunJournal:
        """Read, parse and validate a state.json file.

        Args:
            path (Path): The file to parse.

        Returns:
            RunJournal: The validated journal.
        """
        self.logger.debug("Parsing the journal %s.", path)
        data = self._parse_json(path, self._read_text(path))
        journal = self._to_model(path, data)
        self.logger.info("Parsed %s.", path)
        return journal

    def to_json(self, journal: RunJournal) -> str:
        """Render a journal as JSON text.

        Args:
            journal (RunJournal): The journal to render.

        Returns:
            str: The JSON text, keys sorted and tasks in journal order, ending with one line end.
        """
        self.logger.debug("Rendering the journal as JSON.")
        data = journal.model_dump(mode="json", by_alias=True, exclude_none=True)
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def leftovers(self) -> List[Path]:
        """List the temporary files in the journal's folder.

        Returns:
            List[Path]: The temporary files, sorted.
        """
        folder = self.location().parent
        if not folder.is_dir():
            self.logger.debug("No journal folder at %s.", folder)
            return []
        return sorted(folder.glob(f"{self.TEMPORARY_PREFIX}*{self.TEMPORARY_SUFFIX}"))

    def save(self, journal: RunJournal) -> Path:
        """Write the ticket's journal through a temporary file and a rename.

        Args:
            journal (RunJournal): The journal to write.

        Returns:
            Path: The path written.

        Raises:
            SEJournalUnwritable: If the folder or the file cannot be written.
        """
        target = self.location()
        payload = self.to_json(journal).encode("utf-8")
        self._remove_leftovers()
        try:
            unchanged = target.is_file() and target.read_bytes() == payload
        except OSError:
            unchanged = False
        if unchanged:
            self.logger.debug("The journal %s is unchanged.", target)
            return target
        self._write_atomically(target, payload)
        self.logger.info("Saved %s.", target)
        return target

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
        existing = self.journal()
        if existing is not None:
            self.planner.check_plan(existing, tasks)
            self.logger.debug("The journal of %s matches the plan.", self.ticket)
            return existing
        created = self._build_journal(own_files, tasks, {}, [])
        self.save(created)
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
        existing = self.journal()
        kept = {task.id: task for task in existing.tasks} if existing is not None else {}
        events = existing.events if existing is not None else []
        adopted = self._build_journal(own_files, tasks, kept, events)
        self.save(adopted)
        self.logger.info(
            "Adopted the plan of %s with %d tasks, %d still integrated.",
            self.ticket,
            len(adopted.tasks),
            len(adopted.integrated_ids()),
        )
        return adopted

    def events(self) -> List[JournalEvent]:
        """List the events of the run.

        Returns:
            List[JournalEvent]: The events, oldest first, empty when there is no journal.

        Raises:
            SEJournalUnreadable: If the journal cannot be read.
        """
        journal = self.journal()
        if journal is None:
            self.logger.debug("No journal of %s, so no event.", self.ticket)
            return []
        return list(journal.events)

    def record_event(
        self,
        kind: JournalEventKind,
        by: str = "engine",
        reason: Optional[str] = None,
        pid: Optional[int] = None,
        task: Optional[str] = None,
        waited_s: Optional[float] = None,
    ) -> RunJournal:
        """Record one event of the run at the current time.

        Args:
            kind (JournalEventKind): What happened.
            by (str): Who caused the event.
            reason (Optional[str]): Why the event happened.
            pid (Optional[int]): The id of the process the event is about.
            task (Optional[str]): The id of the task the event is about.
            waited_s (Optional[float]): The time the task waited, in seconds.

        Returns:
            RunJournal: The saved journal.

        Raises:
            SEJournalMissing: If there is no journal.
            SEJournalTransitionRefused: If the model refuses the event.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        journal = self.journal()
        if journal is None:
            self.logger.error("There is no journal of %s for the %s event.", self.ticket, kind.value)
            raise SEJournalMissing(
                f"There is no journal of {self.ticket} to record the {kind.value} event.",
                "Begin the run before recording an event.",
            )
        updated = journal.with_event(self._build_event(kind, by, reason, pid, task, waited_s))
        self.save(updated)
        self.logger.info("Recorded the %s event of %s.", kind.value, self.ticket)
        return updated

    def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal:
        """Record the start of a task.

        Args:
            task_id (str): The id of the task.
            tool (Optional[str]): The AI coding tool the task starts on, none recorded when ``None``.

        Returns:
            RunJournal: The saved journal.

        Raises:
            SEJournalMissing: If there is no journal.
            SEJournalUnknownTask: If the id is not in the journal.
            SEJournalTaskIntegrated: If the task is integrated.
            SEJournalTransitionRefused: If the model refuses the tool.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        journal = self._load(task_id)
        task = self._find(journal, task_id)
        self._refuse_integrated(task)
        self.logger.debug("Starting the task %s from %s.", task_id, task.state.value)
        self.logger.debug("Starting the task %s on the tool %s.", task_id, tool)
        started = self._build_task(
            task.id,
            task.digest,
            JournalTaskState.RUNNING,
            started=self._stamp(),
            tool=tool,
            definition=task.definition,
        )
        return self._commit(journal, started)

    def task_ended(
        self,
        task_id: str,
        state: JournalTaskState,
        handoff: Optional[str] = None,
        shaping: Optional[StepShaping] = None,
    ) -> RunJournal:
        """Record the end of a running task.

        Args:
            task_id (str): The id of the task.
            state (JournalTaskState): ``handed-off``, ``blocked`` or ``failed``.
            handoff (Optional[str]): The path of the patch, required when handed off.
            shaping (Optional[StepShaping]): What shaped the agent of the step, none recorded when ``None``.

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
            tool=task.tool,
            definition=task.definition,
            shaping=shaping,
        )
        return self._commit(journal, ended)

    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal:
        """Record, or clear, the credit wait of a task whose agent has not started.

        Args:
            task_id (str): The id of the task.
            wait (Optional[CreditWait]): The credit the agent waits for, ``None`` to clear the wait.

        Returns:
            RunJournal: The saved journal.

        Raises:
            SEJournalMissing: If there is no journal.
            SEJournalUnknownTask: If the id is not in the journal.
            SEJournalTaskIntegrated: If the task is integrated.
            SEJournalTransitionRefused: If the task is running.
            SEJournalUnreadable: If the journal cannot be read.
            SEJournalUnwritable: If the journal cannot be written.
        """
        journal = self._load(task_id)
        task = self._find(journal, task_id)
        self._refuse_integrated(task)
        if task.state == JournalTaskState.RUNNING:
            self._refuse(task, "A running task cannot wait for credit.")
        waiting = self._build_task(
            task.id,
            task.digest,
            task.state,
            started=task.started.isoformat() if task.started else None,
            ended=task.ended.isoformat() if task.ended else None,
            handoff=task.handoff,
            tool=task.tool,
            definition=task.definition,
            shaping=task.shaping,
            credit_wait=wait,
        )
        updated = self._commit(journal, waiting)
        if wait is None:
            self.logger.info("Cleared the credit wait of the task %s of %s.", task_id, self.ticket)
        else:
            self.logger.info(
                "Recorded the credit wait of the task %s of %s: %s on %s.",
                task_id,
                self.ticket,
                wait.reason.value,
                wait.provider,
            )
        return updated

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
                    tool=task.tool,
                    definition=task.definition,
                    shaping=task.shaping,
                )
                return self._commit(journal, integrated)
            case _:
                self._refuse(task, "Only a handed-off task can be integrated.")
