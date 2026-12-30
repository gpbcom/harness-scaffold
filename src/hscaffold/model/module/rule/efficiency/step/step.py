from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar, Dict, Optional, Type, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.exception import SEInvalidStepShapingException
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.module.rule.efficiency.step.exception import (
    SEInvalidStepFiguresException,
    SEStepFiguresInvalidCost,
    SEStepFiguresInvalidFindings,
    SEStepFiguresInvalidRework,
    SEStepFiguresInvalidShaping,
    SEStepFiguresInvalidTask,
    SEStepFiguresInvalidTicket,
    SEStepFiguresInvalidTimeS,
    SEStepFiguresInvalidTokens,
)


class StepFigures(BaseModel):
    """The figures of one recorded step, compared between variants in the efficiency report.

    Attributes:
        COUNT_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidStepFiguresException]]]): The exception of each count.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ticket of the step.
        task (str): The task of the step.
        shaping (Optional[StepShaping]): What shaped the agent of the step, None when not recorded.
        time_s (Optional[int]): The elapsed seconds, None when not known.
        tokens (Optional[int]): The tokens used, None when not known.
        cost (Optional[float]): The cost, None when not known.
        rework (Optional[int]): The rework, None when not known.
        findings (Optional[int]): The review findings, None when not known.
    """

    COUNT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidStepFiguresException]]] = {
        "time_s": SEStepFiguresInvalidTimeS,
        "tokens": SEStepFiguresInvalidTokens,
        "rework": SEStepFiguresInvalidRework,
        "findings": SEStepFiguresInvalidFindings,
    }

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    ticket: str = Field(description="The ticket of the step.")
    task: str = Field(description="The task of the step.")
    shaping: Optional[StepShaping] = Field(default=None, description="What shaped the agent, None when not recorded.")
    time_s: Optional[int] = Field(default=None, description="The elapsed seconds, None when not known.")
    tokens: Optional[int] = Field(default=None, description="The tokens used, None when not known.")
    cost: Optional[float] = Field(default=None, description="The cost, None when not known.")
    rework: Optional[int] = Field(default=None, description="The rework, None when not known.")
    findings: Optional[int] = Field(default=None, description="The review findings, None when not known.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEStepFiguresInvalidTicket: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEStepFiguresInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEStepFiguresInvalidTask: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEStepFiguresInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("shaping", mode="before")
    def validate_shaping(cls, value: Optional[Union[StepShaping, Dict[str, JsonValue]]]) -> Optional[StepShaping]:
        """Check that ``shaping`` is None or a valid step shaping.

        Args:
            value (Optional[Union[StepShaping, Dict[str, JsonValue]]]): The raw input.

        Returns:
            Optional[StepShaping]: The shaping, or None when not recorded.

        Raises:
            SEStepFiguresInvalidShaping: If the value is no valid step shaping.
        """
        if value is None:
            return None
        try:
            return StepShaping.model_validate(value)
        except (ValidationError, SEInvalidStepShapingException) as error:
            raise SEStepFiguresInvalidShaping(f"Invalid shaping: {value!r}.", "Must be a step shaping.") from error

    @field_validator("time_s", "tokens", "rework", "findings", mode="before")
    def validate_counts(cls, value: JsonValue, info: ValidationInfo) -> Optional[int]:
        """Check that a count is None, when not known, or an integer of zero or more.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being validated.

        Returns:
            Optional[int]: The count, or None when not known.

        Raises:
            SEInvalidStepFiguresException: The exception of the field, if the value is no integer of zero or more.
        """
        if value is None:
            return None
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            field = str(info.field_name)
            key = field.replace("_", "-")
            raise cls.COUNT_EXCEPTIONS[field](f"Invalid {key}: {value!r}.", "Must be an integer >= 0.")
        return value

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: JsonValue) -> Optional[float]:
        """Check that ``cost`` is None, when not known, or a finite number of zero or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[float]: The cost, or None when not known.

        Raises:
            SEStepFiguresInvalidCost: If the value is no finite number of zero or more.
        """
        if value is None:
            return None
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= float_info.max:
            raise SEStepFiguresInvalidCost(f"Invalid cost: {value!r}.", "Must be a finite number >= 0.")
        return float(value)
