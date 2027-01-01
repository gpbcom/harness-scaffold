from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from re import fullmatch
from sys import float_info
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_serializer, field_validator, model_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.engine.orchestrator.run.journal.call.exception import (
    SECallRecordEndedBeforeStarted,
    SECallRecordInvalidAttempts,
    SECallRecordInvalidCall,
    SECallRecordInvalidCommand,
    SECallRecordInvalidCost,
    SECallRecordInvalidEnded,
    SECallRecordInvalidError,
    SECallRecordInvalidKind,
    SECallRecordInvalidModel,
    SECallRecordInvalidProvider,
    SECallRecordInvalidReasoning,
    SECallRecordInvalidStarted,
    SECallRecordInvalidStatus,
    SECallRecordInvalidTask,
    SECallRecordInvalidTicket,
    SECallRecordInvalidTokens,
    SECallRecordInvalidTool,
    SECallRecordInvalidWaitedS,
)
from hscaffold.model.engine.orchestrator.run.journal.call.usage.exception import (
    SECallUsageInvalidCost,
    SECallUsageInvalidTokens,
)
from hscaffold.model.engine.orchestrator.run.journal.call.usage.usage import CallUsage
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class CallRecord(BaseModel):
    """One line of the journal of the one-off calls.

    Attributes:
        NOT_KNOWN (ClassVar[str]): The word written for tokens or a cost that are not known.
        CALL_PATTERN (ClassVar[str]): The pattern ``call`` must match, a uuid4 in hexadecimal.
        ERROR_PATTERN (ClassVar[str]): The pattern ``error`` must match, a type name.
        ATTEMPTS_MIN (ClassVar[int]): The least number of attempts.
        WAITED_S_MIN (ClassVar[float]): The least wait in seconds.
        TOKENS_MIN (ClassVar[int]): The least number of tokens of one model.
        COST_MIN (ClassVar[float]): The least cost in US dollars.
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38), the Python names being read too.
        call (str): The id of the call.
        kind (AgentKind): The kind of agent called.
        task (str): The task of the call.
        ticket (Optional[str]): The ticket the call was made for.
        command (Optional[str]): The command that made the call.
        tool (str): The AI coding tool called.
        provider (Optional[str]): The provider of the model.
        model (Optional[str]): The model called.
        reasoning (Optional[ReasoningLevel]): The reasoning level asked for.
        started (datetime): When the call started, in UTC.
        ended (datetime): When the call ended, in UTC.
        attempts (int): The number of attempts.
        waited_s (float): The time waited for the credit share, in seconds.
        status (CallStatus): How the call ended.
        error (Optional[str]): The type name of the error, never its message.
        tokens (Optional[List[CountEntry]]): The tokens, one entry per model name, ``None`` when not known.
        cost (Optional[float]): The cost in US dollars, ``None`` when not known.
    """

    NOT_KNOWN: ClassVar[str] = "not-known"
    CALL_PATTERN: ClassVar[str] = r"^[0-9a-f]{32}$"
    ERROR_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*$"
    ATTEMPTS_MIN: ClassVar[int] = 0
    WAITED_S_MIN: ClassVar[float] = 0.0
    TOKENS_MIN: ClassVar[int] = 0
    COST_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    call: str = Field(description="The id of the call, a uuid4 in hexadecimal.")
    kind: AgentKind = Field(description="The kind of agent called.")
    task: str = Field(description="The task of the call.")
    ticket: Optional[str] = Field(default=None, description="The ticket the call was made for.")
    command: Optional[str] = Field(default=None, description="The command that made the call.")
    tool: str = Field(description="The AI coding tool called.")
    provider: Optional[str] = Field(default=None, description="The provider of the model.")
    model: Optional[str] = Field(default=None, description="The model called.")
    reasoning: Optional[ReasoningLevel] = Field(default=None, description="The reasoning level asked for.")
    started: datetime = Field(description="When the call started, in UTC.")
    ended: datetime = Field(description="When the call ended, in UTC.")
    attempts: int = Field(description="The number of attempts.")
    waited_s: float = Field(description="The time waited for the credit share, in seconds.")
    status: CallStatus = Field(description="How the call ended.")
    error: Optional[str] = Field(default=None, description="The type name of the error, never its message.")
    tokens: Optional[List[CountEntry]] = Field(default=None, description="The tokens per model, None when not known.")
    cost: Optional[float] = Field(default=None, description="The cost in US dollars, None when not known.")

    @field_validator("call", mode="before")
    def validate_call(cls, value: JsonValue) -> str:
        """Check that ``call`` is a uuid4 in hexadecimal.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The id.

        Raises:
            SECallRecordInvalidCall: If the value does not match ``CALL_PATTERN``.
        """
        if not isinstance(value, str) or not fullmatch(cls.CALL_PATTERN, value):
            raise SECallRecordInvalidCall(f"Invalid call: {value!r}.", "Must be a uuid4 in lowercase hexadecimal.")
        return value

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> AgentKind:
        """Check that ``kind`` is a ``AgentKind`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            AgentKind: The member.

        Raises:
            SECallRecordInvalidKind: If the value is no ``AgentKind``.
        """
        allowed = [member.value for member in AgentKind]
        if isinstance(value, str) and value in allowed:
            return AgentKind(value)
        raise SECallRecordInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECallRecordInvalidTask: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECallRecordInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> Optional[str]:
        """Check that ``ticket`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SECallRecordInvalidTicket: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECallRecordInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that ``command`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SECallRecordInvalidCommand: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECallRecordInvalidCommand(f"Invalid command: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECallRecordInvalidTool: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECallRecordInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("provider", mode="before")
    def validate_provider(cls, value: JsonValue) -> Optional[str]:
        """Check that ``provider`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SECallRecordInvalidProvider: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECallRecordInvalidProvider(f"Invalid provider: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("model", mode="before")
    def validate_model(cls, value: JsonValue) -> Optional[str]:
        """Check that ``model`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SECallRecordInvalidModel: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECallRecordInvalidModel(f"Invalid model: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("reasoning", mode="before")
    def validate_reasoning(cls, value: JsonValue) -> Optional[ReasoningLevel]:
        """Check that ``reasoning`` is a ``ReasoningLevel`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ReasoningLevel]: The member, or ``None``.

        Raises:
            SECallRecordInvalidReasoning: If the value is no ``ReasoningLevel``.
        """
        if value is None:
            return None
        allowed = [member.value for member in ReasoningLevel]
        if isinstance(value, str) and value in allowed:
            return ReasoningLevel(value)
        raise SECallRecordInvalidReasoning(f"Invalid reasoning: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("started", mode="before")
    def validate_started(cls, value: JsonValue) -> datetime:
        """Check that ``started`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SECallRecordInvalidStarted: If the value is no timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError:
                parsed = None
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SECallRecordInvalidStarted(f"Invalid started: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return parsed.astimezone(UTC)

    @field_validator("ended", mode="before")
    def validate_ended(cls, value: JsonValue) -> datetime:
        """Check that ``ended`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SECallRecordInvalidEnded: If the value is no timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError:
                parsed = None
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SECallRecordInvalidEnded(f"Invalid ended: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return parsed.astimezone(UTC)

    @field_validator("attempts", mode="before")
    def validate_attempts(cls, value: JsonValue) -> int:
        """Check that ``attempts`` is an integer that is not negative.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of attempts.

        Raises:
            SECallRecordInvalidAttempts: If the value is no integer of at least ``ATTEMPTS_MIN``.
        """
        if not isinstance(value, int) or isinstance(value, bool) or value < cls.ATTEMPTS_MIN:
            raise SECallRecordInvalidAttempts(
                f"Invalid attempts: {value!r}.", f"Must be an integer of at least {cls.ATTEMPTS_MIN}."
            )
        return value

    @field_validator("waited_s", mode="before")
    def validate_waited_s(cls, value: JsonValue) -> float:
        """Check that ``waited_s`` is a finite number that is not negative.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The wait in seconds.

        Raises:
            SECallRecordInvalidWaitedS: If the value is no finite number of at least ``WAITED_S_MIN``.
        """
        number = value if isinstance(value, (int, float)) and not isinstance(value, bool) else None
        if number is None or not cls.WAITED_S_MIN <= number <= float_info.max:
            raise SECallRecordInvalidWaitedS(
                f"Invalid waited_s: {value!r}.", f"Must be a finite number of at least {cls.WAITED_S_MIN}."
            )
        return float(number)

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> CallStatus:
        """Check that ``status`` is a ``CallStatus`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CallStatus: The member.

        Raises:
            SECallRecordInvalidStatus: If the value is no ``CallStatus``.
        """
        allowed = [member.value for member in CallStatus]
        if isinstance(value, str) and value in allowed:
            return CallStatus(value)
        raise SECallRecordInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("error", mode="before")
    def validate_error(cls, value: JsonValue) -> Optional[str]:
        """Check that ``error`` is a type name, so that no message reaches the journal.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The type name, or ``None``.

        Raises:
            SECallRecordInvalidError: If the value does not match ``ERROR_PATTERN``.

        Notes:
            - **The refused value is not quoted**, since it may hold a credential (REQ-T08-03).
        """
        if value is None:
            return None
        if not isinstance(value, str) or not fullmatch(cls.ERROR_PATTERN, value):
            raise SECallRecordInvalidError("Invalid error.", "Must be the name of a type, with no message.")
        return value

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: Optional[Union[JsonValue, List[CountEntry]]]) -> Optional[List[CountEntry]]:
        """Check ``tokens`` as ``CallUsage`` does.

        Args:
            value (Optional[Union[JsonValue, List[CountEntry]]]): A mapping of model names to counts, or a list of
                entries or of their mappings.

        Returns:
            Optional[List[CountEntry]]: One entry per model name, or ``None`` when not known.

        Raises:
            SECallRecordInvalidTokens: If ``CallUsage`` refuses the value.
        """
        try:
            return CallUsage.model_validate({"tokens": value}).tokens
        except SECallUsageInvalidTokens as error:
            raise SECallRecordInvalidTokens(error.cause, error.action) from error

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: JsonValue) -> Optional[float]:
        """Check ``cost`` as ``CallUsage`` does, ``NOT_KNOWN`` standing for ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[float]: The cost in US dollars, or ``None`` when not known.

        Raises:
            SECallRecordInvalidCost: If ``CallUsage`` refuses the value.
        """
        if value == cls.NOT_KNOWN:
            return None
        try:
            return CallUsage.model_validate({"cost": value}).cost
        except SECallUsageInvalidCost as error:
            raise SECallRecordInvalidCost(error.cause, error.action) from error

    @model_validator(mode="after")
    def validate_times(self) -> CallRecord:  # noqa: N804
        """Check that the call does not end before it starts.

        Returns:
            CallRecord: The record, unchanged.

        Raises:
            SECallRecordEndedBeforeStarted: If ``ended`` is earlier than ``started``.
        """
        if self.ended < self.started:
            raise SECallRecordEndedBeforeStarted(
                f"Invalid ended: {self.ended.isoformat()} is earlier than started.",
                "Must not be earlier than started.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_serializer("tokens")
    def serialize_tokens(self, value: Optional[List[CountEntry]]) -> Union[Dict[str, int], str]:
        """Write the tokens as the mapping of model names to counts, or ``NOT_KNOWN`` when not known.

        Args:
            value (Optional[List[CountEntry]]): The entries.

        Returns:
            Union[Dict[str, int], str]: The tokens per model in the order of the entries, or ``NOT_KNOWN`` for ``None``.
        """
        return self.NOT_KNOWN if value is None else {entry.key: entry.count for entry in value}

    @field_serializer("cost")
    def serialize_cost(self, value: Optional[float]) -> Union[float, str]:
        """Write ``NOT_KNOWN`` for a cost that is not known.

        Args:
            value (Optional[float]): The cost.

        Returns:
            Union[float, str]: The cost, or ``NOT_KNOWN`` for ``None``.
        """
        return self.NOT_KNOWN if value is None else value

    def line(self) -> str:
        """Give the record as one line of the journal.

        Returns:
            str: The record as JSON with kebab-case keys, with no line feed.
        """
        return self.model_dump_json(by_alias=True)
