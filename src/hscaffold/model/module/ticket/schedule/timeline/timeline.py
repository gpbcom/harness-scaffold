from __future__ import annotations

# Standard library imports
import re
from sys import float_info
from typing import ClassVar, Dict

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.timeline.exception import (
    SEScenarioScheduleInvalidEndsH,
    SEScenarioScheduleInvalidLanes,
    SEScenarioScheduleInvalidName,
    SEScenarioScheduleInvalidReviewFactor,
    SEScenarioScheduleInvalidStartsH,
    SEScenarioScheduleTicketsDiffer,
)


class ScenarioSchedule(BaseModel):
    """The start and merge hour of every software ticket in one scenario (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket id, as ``T0.01``.
        LANES_MIN (ClassVar[int]): The smallest number of lanes.
        REVIEW_FACTOR_MIN (ClassVar[float]): The bound the review factor must be greater than.
        STARTS_H_MIN (ClassVar[float]): The smallest start hour.
        ENDS_H_MIN (ClassVar[float]): The smallest end hour.
        name (str): The name of the scenario.
        lanes (int): The number of tickets worked at once.
        review_factor (float): The factor applied to the review hours.
        starts_h (Dict[str, float]): The start hour of each ticket, by id.
        ends_h (Dict[str, float]): The merge hour of each ticket, by id.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    LANES_MIN: ClassVar[int] = 1
    REVIEW_FACTOR_MIN: ClassVar[float] = 0.0
    STARTS_H_MIN: ClassVar[float] = 0.0
    ENDS_H_MIN: ClassVar[float] = 0.0

    name: str = Field(description="The name of the scenario.")
    lanes: int = Field(description="The number of tickets worked at once.")
    review_factor: float = Field(description="The factor applied to the review hours.")
    starts_h: Dict[str, float] = Field(default={}, description="The start hour of each ticket, by id.")
    ends_h: Dict[str, float] = Field(default={}, description="The merge hour of each ticket, by id.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEScenarioScheduleInvalidName: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEScenarioScheduleInvalidName(
                f"Invalid name: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return text

    @field_validator("lanes", mode="before")
    def validate_lanes(cls, value: JsonValue) -> int:
        """Check that ``lanes`` is an integer of ``LANES_MIN`` or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SEScenarioScheduleInvalidLanes: If the value is no such integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LANES_MIN:
            raise SEScenarioScheduleInvalidLanes(
                f"Invalid lanes: {value!r}.",  # noqa: E501
                f"Must be an integer of {cls.LANES_MIN} or more.",
            )
        return value

    @field_validator("review_factor", mode="before")
    def validate_review_factor(cls, value: JsonValue) -> float:
        """Check that ``review_factor`` is a finite number greater than ``REVIEW_FACTOR_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The number.

        Raises:
            SEScenarioScheduleInvalidReviewFactor: If the value is no such number.
        """
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.REVIEW_FACTOR_MIN < value <= float_info.max
        ):
            raise SEScenarioScheduleInvalidReviewFactor(
                f"Invalid review_factor: {value!r}.",  # noqa: E501
                f"Must be a finite number greater than {cls.REVIEW_FACTOR_MIN}.",
            )
        return float(value)

    @field_validator("starts_h", "ends_h", mode="before")
    def validate_hours(cls, value: JsonValue, info: ValidationInfo) -> Dict[str, float]:
        """Check that ``starts_h`` or ``ends_h`` maps ticket ids to finite hours of zero or more.

        Args:
            value (JsonValue): The raw mapping.
            info (ValidationInfo): Names the field being checked.

        Returns:
            Dict[str, float]: The hours by id, empty for ``None``.

        Raises:
            SEScenarioScheduleInvalidStartsH: If ``starts_h`` has another shape.
            SEScenarioScheduleInvalidEndsH: If ``ends_h`` has another shape.
        """
        if value is None:
            return {}
        starting = info.field_name == "starts_h"
        lowest = cls.STARTS_H_MIN if starting else cls.ENDS_H_MIN
        entries = value if isinstance(value, dict) else {}
        hours = {
            key: float(hour)
            for key, hour in entries.items()
            if re.fullmatch(cls.ID_PATTERN, key, re.ASCII)
            and isinstance(hour, (int, float))
            and not isinstance(hour, bool)
            and lowest <= hour <= float_info.max
        }
        if not isinstance(value, dict) or len(hours) != len(entries):
            refused = SEScenarioScheduleInvalidStartsH if starting else SEScenarioScheduleInvalidEndsH
            raise refused(
                f"Invalid {info.field_name}: {value!r}.",  # noqa: E501
                f"Must be a mapping of ticket ids to finite hours of {lowest} or more.",
            )
        return hours

    @model_validator(mode="after")
    def validate_tickets(self) -> ScenarioSchedule:  # noqa: N804
        """Check that the starts and the ends hold the same tickets and that no ticket ends before it starts.

        Returns:
            ScenarioSchedule: The schedule.

        Raises:
            SEScenarioScheduleTicketsDiffer: If the tickets differ or an end is before its start.
        """
        if self.starts_h.keys() != self.ends_h.keys() or any(
            self.ends_h[ticket_id] < start_h for ticket_id, start_h in self.starts_h.items()
        ):
            raise SEScenarioScheduleTicketsDiffer(
                f"The starts and the ends of scenario {self.name} do not match.",  # noqa: E501
                "Give each ticket one start and one end that is not before it.",
            )
        return self
