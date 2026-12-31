from __future__ import annotations

# Standard library imports
from collections.abc import Mapping
from datetime import UTC, datetime
from re import fullmatch
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.task.exception import (
    SEJournalTaskEndedBeforeStarted,
    SEJournalTaskInvalidCreditWait,
    SEJournalTaskInvalidDefinition,
    SEJournalTaskInvalidDigest,
    SEJournalTaskInvalidEnded,
    SEJournalTaskInvalidHandoff,
    SEJournalTaskInvalidId,
    SEJournalTaskInvalidShaping,
    SEJournalTaskInvalidStarted,
    SEJournalTaskInvalidState,
    SEJournalTaskInvalidTool,
    SEJournalTaskMissingHandoff,
    SEJournalTaskMissingStarted,
)
from hscaffold.model.engine.orchestrator.run.shaping.exception import SEInvalidStepShapingException
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping


class JournalTask(BaseModel):
    """One task of a run, as the run journal records it.

    Attributes:
        DIGEST_PREFIX (ClassVar[str]): The prefix of ``digest``.
        DIGEST_HEX_LENGTH (ClassVar[int]): The number of hexadecimal characters after the prefix.
        TOOL_PATTERN (ClassVar[str]): The kebab-case pattern ``tool`` must match.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        id (str): The id of the task in the plan.
        digest (str): The digest of the task as the plan wrote it.
        state (JournalTaskState): The state of the task.
        started (Optional[datetime]): When the task last started, in UTC.
        ended (Optional[datetime]): When the task last ended, in UTC.
        handoff (Optional[str]): The POSIX path of the patch the task handed off.
        tool (Optional[str]): The AI coding tool the task last started on.
        definition (Optional[str]): The digest of the task's material fields when it was approved.
        shaping (Optional[StepShaping]): What shaped the agent of the task's last step, None when not known.
        credit_wait (Optional[CreditWait]): The credit the agent of the task waits for, with its provider and why,
            None when it waits for none.
    """

    DIGEST_PREFIX: ClassVar[str] = "sha256:"
    DIGEST_HEX_LENGTH: ClassVar[int] = 64
    TOOL_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    id: str = Field(description="The id of the task in the plan.")
    digest: str = Field(description="The digest of the task as the plan wrote it.")
    state: JournalTaskState = Field(default=JournalTaskState.PENDING, description="The state of the task.")
    started: Optional[datetime] = Field(default=None, description="When the task last started, in UTC.")
    ended: Optional[datetime] = Field(default=None, description="When the task last ended, in UTC.")
    handoff: Optional[str] = Field(default=None, description="The POSIX path of the patch the task handed off.")
    tool: Optional[str] = Field(default=None, description="The AI coding tool the task last started on.")
    definition: Optional[str] = Field(
        default=None,
        description="The digest of the task's material fields when it was approved: "
        "agent, files, interface, depends-on, done-when and the code its brief quotes.",
    )
    shaping: Optional[StepShaping] = Field(
        default=None, description="What shaped the agent of the task's last step, or None when not known."
    )
    credit_wait: Optional[CreditWait] = Field(
        default=None,
        description="The credit the agent of the task waits for, with its provider and why, "
        "None when it waits for none.",
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEJournalTaskInvalidId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEJournalTaskInvalidId(f"Invalid id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` is the prefix and lowercase hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The digest.

        Raises:
            SEJournalTaskInvalidDigest: If the value is no string or has a bad format.
        """
        prefix = cls.DIGEST_PREFIX
        digits = value[len(prefix) :] if isinstance(value, str) and value.startswith(prefix) else ""
        valid = len(digits) == cls.DIGEST_HEX_LENGTH and all(char in "0123456789abcdef" for char in digits)
        if not isinstance(value, str) or not valid:
            raise SEJournalTaskInvalidDigest(
                f"Invalid digest: {value!r}.",
                f"Must be {prefix!r} followed by {cls.DIGEST_HEX_LENGTH} lowercase hexadecimal characters.",
            )
        return value

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> JournalTaskState:
        """Check that ``state`` is a state or its value, and that ``None`` becomes pending.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JournalTaskState: The state.

        Raises:
            SEJournalTaskInvalidState: If the value is no state.
        """
        if value is None:
            return JournalTaskState.PENDING
        if isinstance(value, JournalTaskState):
            return value
        allowed = [state.value for state in JournalTaskState]
        if isinstance(value, str) and value in allowed:
            return JournalTaskState(value)
        raise SEJournalTaskInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("started", mode="before")
    def validate_started(cls, value: JsonValue) -> Optional[datetime]:
        """Check that ``started`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[datetime]: The time in UTC, or ``None``.

        Raises:
            SEJournalTaskInvalidStarted: If the value is no timezone-aware time.
        """
        if value is None:
            return None
        moment: Union[JsonValue, datetime, None] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SEJournalTaskInvalidStarted(f"Invalid started: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("ended", mode="before")
    def validate_ended(cls, value: JsonValue) -> Optional[datetime]:
        """Check that ``ended`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[datetime]: The time in UTC, or ``None``.

        Raises:
            SEJournalTaskInvalidEnded: If the value is no timezone-aware time.
        """
        if value is None:
            return None
        moment: Union[JsonValue, datetime, None] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SEJournalTaskInvalidEnded(f"Invalid ended: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("handoff", mode="before")
    def validate_handoff(cls, value: JsonValue) -> Optional[str]:
        """Check that ``handoff`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEJournalTaskInvalidHandoff: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEJournalTaskInvalidHandoff(f"Invalid handoff: {value!r}.", "Must be a non-empty POSIX path.")
        return text

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> Optional[str]:
        """Check that ``tool`` is the kebab-case name of a tool and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name, or ``None``.

        Raises:
            SEJournalTaskInvalidTool: If the value is no string or is no kebab-case name.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.TOOL_PATTERN, text):
            raise SEJournalTaskInvalidTool(
                f"Invalid tool: {value!r}.", "Must be the kebab-case name of a tool of ai-tools."
            )
        return text

    @field_validator("definition", mode="before")
    def validate_definition(cls, value: JsonValue) -> Optional[str]:
        """Check that ``definition`` is the prefix and lowercase hexadecimal characters, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped digest, or ``None``.

        Raises:
            SEJournalTaskInvalidDefinition: If the value is no string or has a bad format.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        prefix = cls.DIGEST_PREFIX
        digits = text[len(prefix) :] if text.startswith(prefix) else ""
        if len(digits) != cls.DIGEST_HEX_LENGTH or any(char not in "0123456789abcdef" for char in digits):
            raise SEJournalTaskInvalidDefinition(
                f"Invalid definition: {value!r}.",
                f"Must be {prefix!r} followed by {cls.DIGEST_HEX_LENGTH} lowercase hexadecimal characters.",
            )
        return text

    @field_validator("shaping", mode="before")
    def validate_shaping(cls, value: Union[JsonValue, StepShaping]) -> Optional[StepShaping]:
        """Check that ``shaping`` is a step shaping or its kebab-case keys.

        Args:
            value (Union[JsonValue, StepShaping]): The raw input.

        Returns:
            Optional[StepShaping]: The shaping, or ``None``.

        Raises:
            SEJournalTaskInvalidShaping: If the value is no valid step shaping.
        """
        if value is None:
            return None
        try:
            return StepShaping.model_validate(value)
        except (ValidationError, SEInvalidStepShapingException) as error:
            raise SEJournalTaskInvalidShaping(f"Invalid shaping: {value!r}.", "Must be a step shaping.") from error

    @field_validator("credit_wait", mode="before")
    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]:
        """Check that ``credit_wait`` is a credit wait or its keys.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[CreditWait]: The credit wait, or ``None``.

        Raises:
            SEJournalTaskInvalidCreditWait: If the value is no valid credit wait.
        """
        if value is None or isinstance(value, CreditWait):
            return value
        cause = None
        if isinstance(value, Mapping):
            try:
                return CreditWait.model_validate(value)
            except (ValidationError, SEInvalidModelException) as error:
                cause = error
        raise SEJournalTaskInvalidCreditWait(
            f"Invalid credit wait: {value!r}.",  # noqa: E501
            "Must be a credit wait with its task, provider and reason.",
        ) from cause

    @model_validator(mode="after")
    def validate_consistency(self) -> JournalTask:  # noqa: N804
        """Check that the times and the handoff agree with the state.

        Returns:
            JournalTask: The task, unchanged.

        Raises:
            SEJournalTaskEndedBeforeStarted: If ``ended`` is earlier than ``started``.
            SEJournalTaskMissingStarted: If the task is running with no ``started``.
            SEJournalTaskMissingHandoff: If the task is handed off or integrated with no ``handoff``.
        """
        if self.started is not None and self.ended is not None and self.ended < self.started:
            raise SEJournalTaskEndedBeforeStarted(
                f"Invalid ended: {self.ended.isoformat()} is earlier than started.",
                "Must not be earlier than started.",
            )
        if self.state == JournalTaskState.RUNNING and self.started is None:
            raise SEJournalTaskMissingStarted(
                f"Invalid started: None for task {self.id!r}.", "Must be set while the task is running."
            )
        if self.state in (JournalTaskState.HANDED_OFF, JournalTaskState.INTEGRATED) and self.handoff is None:
            raise SEJournalTaskMissingHandoff(
                f"Invalid handoff: None for task {self.id!r}.", f"Must be set when the state is {self.state.value}."
            )
        return self
