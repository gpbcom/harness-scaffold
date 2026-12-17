from __future__ import annotations

# Standard library imports
from datetime import datetime
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.result.exception import (
    SEAgentResultEndedBeforeStarted,
    SEAgentResultInvalidEnded,
    SEAgentResultInvalidLacks,
    SEAgentResultInvalidOutput,
    SEAgentResultInvalidStarted,
    SEAgentResultInvalidStatus,
    SEAgentResultInvalidTaskId,
)


class AgentResult(BaseModel):
    """What one agent run of a task returned.

    Attributes:
        task_id (str): The identifier of the task the run was for.
        status (AgentStatus): How the run ended.
        output (AgentOutput): What the AI tool produced.
        started (datetime): When the run started, timezone-aware.
        ended (datetime): When the run ended, timezone-aware.
        lacks (List[Lack]): What the tool lacked during the run.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="The identifier of the task the run was for.")
    status: AgentStatus = Field(description="How the run ended.")
    output: AgentOutput = Field(description="What the AI tool produced.")
    started: datetime = Field(description="When the run started, timezone-aware.")
    ended: datetime = Field(description="When the run ended, timezone-aware.")
    lacks: List[Lack] = Field(default_factory=list, description="What the tool lacked during the run.")

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: JsonValue) -> str:
        """Check that the task id is a non-empty string.

        Args:
            value (JsonValue): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SEAgentResultInvalidTaskId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAgentResultInvalidTaskId(
                f"Invalid task_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> AgentStatus:
        """Check that the status is an ``AgentStatus`` or its string value.

        Args:
            value (JsonValue): The raw status.

        Returns:
            AgentStatus: The status.

        Raises:
            SEAgentResultInvalidStatus: If the value is not a status.
        """
        if isinstance(value, AgentStatus):
            return value
        if isinstance(value, str) and value in {status.value for status in AgentStatus}:
            return AgentStatus(value)
        raise SEAgentResultInvalidStatus(
            f"Invalid status: {value!r}.",
            "Must be one of done, blocked or failed.",
        )

    @field_validator("output", mode="before")
    def validate_output(cls, value: Optional[JsonValue]) -> AgentOutput:
        """Check that the output is an ``AgentOutput`` or a dictionary that is one.

        Args:
            value (Optional[JsonValue]): The raw output.

        Returns:
            AgentOutput: The output.

        Raises:
            SEAgentResultInvalidOutput: If the value is not an output.
        """
        if isinstance(value, AgentOutput):
            return value
        if isinstance(value, dict):
            try:
                return AgentOutput.model_validate(value)
            except (ValidationError, SEInvalidModelException) as error:
                raise SEAgentResultInvalidOutput(
                    f"Invalid output: {value!r}.",
                    "Must be a valid agent output.",
                ) from error
        raise SEAgentResultInvalidOutput(
            f"Invalid output: {value!r}.",
            "Must be an agent output or a dictionary.",
        )

    @field_validator("started", mode="before")
    def validate_started(cls, value: Optional[JsonValue]) -> datetime:
        """Check that the start is a timezone-aware datetime or an ISO 8601 string with an offset.

        Args:
            value (Optional[JsonValue]): The raw start.

        Returns:
            datetime: The start.

        Raises:
            SEAgentResultInvalidStarted: If the value is not a timezone-aware moment.
        """
        moment: Optional[datetime] = None
        if isinstance(value, datetime):
            moment = value
        elif isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if moment is None or moment.tzinfo is None or moment.utcoffset() is None:
            raise SEAgentResultInvalidStarted(
                f"Invalid started: {value!r}.",
                "Must be a timezone-aware datetime or an ISO 8601 string with an offset.",
            )
        return moment

    @field_validator("ended", mode="before")
    def validate_ended(cls, value: Optional[JsonValue]) -> datetime:
        """Check that the end is a timezone-aware datetime or an ISO 8601 string with an offset.

        Args:
            value (Optional[JsonValue]): The raw end.

        Returns:
            datetime: The end.

        Raises:
            SEAgentResultInvalidEnded: If the value is not a timezone-aware moment.
        """
        moment: Optional[datetime] = None
        if isinstance(value, datetime):
            moment = value
        elif isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if moment is None or moment.tzinfo is None or moment.utcoffset() is None:
            raise SEAgentResultInvalidEnded(
                f"Invalid ended: {value!r}.",
                "Must be a timezone-aware datetime or an ISO 8601 string with an offset.",
            )
        return moment

    @field_validator("lacks", mode="before")
    def validate_lacks(cls, value: Optional[JsonValue]) -> List[Lack]:
        """Check that the lacks are a list of ``Lack`` or of dictionaries that are one.

        Args:
            value (Optional[JsonValue]): The raw lacks.

        Returns:
            List[Lack]: The lacks.

        Raises:
            SEAgentResultInvalidLacks: If the value is neither None nor such a list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEAgentResultInvalidLacks(
                f"Invalid lacks: {value!r}.",
                "Must be a list of lacks.",
            )
        lacks: List[Lack] = []
        for item in value:
            if isinstance(item, Lack):
                lacks.append(item)
                continue
            try:
                lacks.append(Lack.model_validate(item))
            except (ValidationError, SEInvalidModelException) as error:
                raise SEAgentResultInvalidLacks(
                    f"Invalid lacks: {value!r}.",
                    "Must be a list of lacks.",
                ) from error
        return lacks

    @model_validator(mode="after")
    def validate_times(self) -> AgentResult:  # noqa: N804
        """Check that the run did not end before it started.

        Returns:
            AgentResult: The result itself.

        Raises:
            SEAgentResultEndedBeforeStarted: If ``ended`` is earlier than ``started``.
        """
        if self.ended < self.started:
            raise SEAgentResultEndedBeforeStarted(
                f"Invalid ended: {self.ended.isoformat()!r}.",
                f"Must not be earlier than started, {self.started.isoformat()!r}.",
            )
        return self
