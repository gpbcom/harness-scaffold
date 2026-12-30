from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Set

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    ValidationError,
    field_validator,
    model_serializer,
    model_validator,
)

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.engine.orchestrator.run.journal.event.exception import SEInvalidJournalEventException
from hscaffold.model.engine.orchestrator.run.journal.exception import (
    SERunJournalDuplicateTask,
    SERunJournalInvalidEvents,
    SERunJournalInvalidOwnFiles,
    SERunJournalInvalidPlanDigest,
    SERunJournalInvalidTasks,
    SERunJournalInvalidTicket,
    SERunJournalUnknownTask,
)
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class RunJournal(BaseModel):
    """The journal of one ticket run, kept so that a stopped run can resume.

    Attributes:
        PLAN_DIGEST_PREFIX (ClassVar[str]): The prefix of ``plan_digest``.
        PLAN_DIGEST_HEX_LENGTH (ClassVar[int]): The number of hexadecimal characters after the prefix.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The id of the ticket.
        plan_digest (str): The digest of the plan the run follows.
        own_files (List[str]): The files the ticket owns.
        tasks (List[JournalTask]): The tasks of the plan, in plan order, each with its state.
        events (List[JournalEvent]): The launches, starts, stops and ends of the run, in the order they were
            recorded. Left out of the file while there is none.
    """

    PLAN_DIGEST_PREFIX: ClassVar[str] = "sha256:"
    PLAN_DIGEST_HEX_LENGTH: ClassVar[int] = 64

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    ticket: str = Field(description="The id of the ticket.")
    plan_digest: str = Field(description="The digest of the plan the run follows.")
    own_files: List[str] = Field(description="The files the ticket owns.")
    tasks: List[JournalTask] = Field(description="The tasks of the plan, in plan order, each with its state.")
    events: List[JournalEvent] = Field(
        default_factory=list, description="The launches, starts, stops and ends of the run, in recorded order."
    )

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a non-empty name that is safe in a path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket.

        Raises:
            SERunJournalInvalidTicket: If the value is no string, is empty or is not a safe name.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "/" in text or "\\" in text or text in (".", ".."):
            raise SERunJournalInvalidTicket(
                f"Invalid ticket: {value!r}.", "Must be a non-empty name with no slash, no backslash, and not . or .."
            )
        return text

    @field_validator("plan_digest", mode="before")
    def validate_plan_digest(cls, value: JsonValue) -> str:
        """Check that ``plan_digest`` is the prefix and lowercase hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The digest.

        Raises:
            SERunJournalInvalidPlanDigest: If the value is no string or has a bad format.
        """
        prefix = cls.PLAN_DIGEST_PREFIX
        digits = value[len(prefix) :] if isinstance(value, str) and value.startswith(prefix) else ""
        valid = len(digits) == cls.PLAN_DIGEST_HEX_LENGTH and all(char in "0123456789abcdef" for char in digits)
        if not isinstance(value, str) or not valid:
            raise SERunJournalInvalidPlanDigest(
                f"Invalid plan-digest: {value!r}.",
                f"Must be {prefix!r} followed by {cls.PLAN_DIGEST_HEX_LENGTH} lowercase hexadecimal characters.",
            )
        return value

    @field_validator("own_files", mode="before")
    def validate_own_files(cls, value: JsonValue) -> List[str]:
        """Check that ``own_files`` is a non-empty list of unique non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped files.

        Raises:
            SERunJournalInvalidOwnFiles: If the value is no list, is empty, or holds a bad or repeated entry.
        """
        action = "Must be a non-empty list of unique non-empty strings."
        if not isinstance(value, list) or not value:
            raise SERunJournalInvalidOwnFiles(f"Invalid own-files: {value!r}.", action)
        files: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if not text or text in files:
                raise SERunJournalInvalidOwnFiles(f"Invalid own-files: {value!r}.", action)
            files.append(text)
        return files

    @field_validator("tasks", mode="before")
    def validate_tasks(cls, value: JsonValue) -> JsonValue:
        """Check that ``tasks`` is a non-empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SERunJournalInvalidTasks: If the value is no list or is empty.
        """
        if not isinstance(value, list) or not value:
            raise SERunJournalInvalidTasks(f"Invalid tasks: {value!r}.", "Must be a non-empty list of tasks.")
        return value

    @field_validator("events", mode="before")
    def validate_events(cls, value: JsonValue) -> List[JournalEvent]:
        """Check that ``events`` is a list of events, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JournalEvent]: The events, in the same order.

        Raises:
            SERunJournalInvalidEvents: If the value is no list or one of its items is no valid event.
        """
        if value is None:
            return []
        action = "Must be a list of valid events."
        if not isinstance(value, list):
            raise SERunJournalInvalidEvents(f"Invalid events: {value!r}.", action)
        try:
            return [JournalEvent.model_validate(item) for item in value]
        except (SEInvalidJournalEventException, ValidationError) as error:
            raise SERunJournalInvalidEvents(f"Invalid events: {value!r}.", action) from error

    @model_validator(mode="after")
    def validate_unique_tasks(self) -> RunJournal:  # noqa: N804
        """Check that no two tasks share one id.

        Returns:
            RunJournal: The journal, unchanged.

        Raises:
            SERunJournalDuplicateTask: If two tasks have the same ``id``.
        """
        ids: Set[str] = set()
        for item in self.tasks:
            if item.id in ids:
                raise SERunJournalDuplicateTask(
                    f"Invalid tasks[].id: {item.id!r} is listed twice.", "Must list each id once."
                )
            ids.add(item.id)
        return self

    @model_serializer(mode="wrap")
    def serialize_journal(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the journal, leaving out the ``events`` key while it holds no event.

        Args:
            handler (Callable): The default serialiser of the model.

        Returns:
            Dict[str, JsonValue]: The dumped fields.
        """
        data = handler(self)
        if not self.events:
            data.pop("events", None)
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def task(self, task_id: str) -> Optional[JournalTask]:
        """Find one task.

        Args:
            task_id (str): The id to look for.

        Returns:
            Optional[JournalTask]: The task with that id, or ``None``.
        """
        for item in self.tasks:
            if item.id == task_id:
                return item
        return None

    def with_task(self, task: JournalTask) -> RunJournal:
        """Replace one task.

        Args:
            task (JournalTask): The new task, which replaces the one with the same id.

        Returns:
            RunJournal: A new journal, this one being unchanged.

        Raises:
            SERunJournalUnknownTask: If no task has the id of ``task``.
        """
        if self.task(task.id) is None:
            raise SERunJournalUnknownTask(f"Invalid task: {task.id!r}.", "Must be the id of a task of the journal.")
        tasks = [task if item.id == task.id else item for item in self.tasks]
        return RunJournal.model_validate(
            {
                "ticket": self.ticket,
                "plan-digest": self.plan_digest,
                "own-files": self.own_files,
                "tasks": tasks,
                "events": self.events,
            }
        )

    def with_event(self, event: JournalEvent) -> RunJournal:
        """Append one event.

        Args:
            event (JournalEvent): The event to record.

        Returns:
            RunJournal: A new journal, this one being unchanged.
        """
        return RunJournal.model_validate(
            {
                "ticket": self.ticket,
                "plan-digest": self.plan_digest,
                "own-files": self.own_files,
                "tasks": self.tasks,
                "events": [*self.events, event],
            }
        )

    def last_event(self, kinds: List[JournalEventKind]) -> Optional[JournalEvent]:
        """Find the last event of some kinds.

        Args:
            kinds (List[JournalEventKind]): The kinds to look for.

        Returns:
            Optional[JournalEvent]: The last event, in list order, of one of those kinds, or ``None``.
        """
        for item in reversed(self.events):
            if item.kind in kinds:
                return item
        return None

    def integrated_ids(self) -> List[str]:
        """Give the ids of the integrated tasks.

        Returns:
            List[str]: The ids of the integrated tasks, in journal order.
        """
        return [item.id for item in self.tasks if item.state == JournalTaskState.INTEGRATED]

    def is_finished(self) -> bool:
        """Tell whether every task is integrated.

        Returns:
            bool: ``True`` when every task is integrated.
        """
        return all(item.state == JournalTaskState.INTEGRATED for item in self.tasks)
