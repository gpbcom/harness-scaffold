from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar, Dict, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.hour.exception import (
    SEGraphHoursInvalidAgent,
    SEGraphHoursInvalidCalibration,
    SEGraphHoursInvalidHuman,
    SEGraphHoursInvalidPerDayH,
    SEGraphHoursSizesDiffer,
)


class GraphHours(BaseModel):
    """The agent and review hours of each size, and the hours of a working day (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        HOURS_MIN (ClassVar[float]): The fewest hours of a size.
        PER_DAY_H_MIN (ClassVar[float]): The bound the hours of a day must be greater than.
        agent (Dict[str, float]): The agent hours of each size.
        human (Dict[str, float]): The review hours of each size.
        per_day_h (float): The hours of a working day, written ``per_day``.
        calibration (Optional[Calibration]): The calibration of the agent hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    HOURS_MIN: ClassVar[float] = 0.0
    PER_DAY_H_MIN: ClassVar[float] = 0.0

    agent: Dict[str, float] = Field(description="The agent hours of each size.")
    human: Dict[str, float] = Field(description="The review hours of each size.")
    per_day_h: float = Field(alias="per_day", description="The hours of a working day.")
    calibration: Optional[Calibration] = Field(default=None, description="The calibration of the agent hours.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``agent`` maps sizes to hours and strip the sizes.

        Args:
            value (JsonValue): The raw mapping.

        Returns:
            Dict[str, JsonValue]: The mapping with stripped sizes.

        Raises:
            SEGraphHoursInvalidAgent: If the value is no non-empty mapping of distinct sizes to hours.
        """
        entries = value if isinstance(value, dict) else {}
        sizes = [size.strip() for size in entries if isinstance(size, str) and size.strip()]
        if (
            not entries
            or len(set(sizes)) != len(entries)
            or any(
                isinstance(hours, bool)
                or not isinstance(hours, (int, float))
                or not cls.HOURS_MIN <= hours <= float_info.max
                for hours in entries.values()
            )
        ):
            raise SEGraphHoursInvalidAgent(
                f"Invalid agent: {value!r}.",  # noqa: E501
                "Must be a non-empty mapping of distinct sizes to finite numbers of 0 or more.",
            )
        return dict(zip(sizes, entries.values(), strict=True))

    @field_validator("human", mode="before")
    def validate_human(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``human`` maps sizes to hours and strip the sizes.

        Args:
            value (JsonValue): The raw mapping.

        Returns:
            Dict[str, JsonValue]: The mapping with stripped sizes.

        Raises:
            SEGraphHoursInvalidHuman: If the value is no non-empty mapping of distinct sizes to hours.
        """
        entries = value if isinstance(value, dict) else {}
        sizes = [size.strip() for size in entries if isinstance(size, str) and size.strip()]
        if (
            not entries
            or len(set(sizes)) != len(entries)
            or any(
                isinstance(hours, bool)
                or not isinstance(hours, (int, float))
                or not cls.HOURS_MIN <= hours <= float_info.max
                for hours in entries.values()
            )
        ):
            raise SEGraphHoursInvalidHuman(
                f"Invalid human: {value!r}.",  # noqa: E501
                "Must be a non-empty mapping of distinct sizes to finite numbers of 0 or more.",
            )
        return dict(zip(sizes, entries.values(), strict=True))

    @field_validator("per_day_h", mode="before")
    def validate_per_day_h(cls, value: JsonValue) -> float:
        """Check that ``per_day_h`` is a finite number greater than ``PER_DAY_H_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The number.

        Raises:
            SEGraphHoursInvalidPerDayH: If the value is no such number.
        """
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.PER_DAY_H_MIN < value <= float_info.max
        ):
            raise SEGraphHoursInvalidPerDayH(
                f"Invalid per_day: {value!r}.",  # noqa: E501
                "Must be a finite number greater than 0.",
            )
        return float(value)

    @field_validator("calibration", mode="before")
    def validate_calibration(cls, value: Union[JsonValue, Calibration]) -> Union[JsonValue, Calibration]:
        """Check that ``calibration`` is absent, a calibration or a mapping.

        Args:
            value (Union[JsonValue, Calibration]): The raw input.

        Returns:
            Union[JsonValue, Calibration]: The input, which Pydantic then validates.

        Raises:
            SEGraphHoursInvalidCalibration: If the value is neither.
        """
        if value is not None and not isinstance(value, (dict, Calibration)):
            raise SEGraphHoursInvalidCalibration(
                f"Invalid calibration: {value!r}.",  # noqa: E501
                "Must be a mapping.",
            )
        return value

    @model_validator(mode="after")
    def validate_sizes(self) -> GraphHours:  # noqa: N804
        """Check that the agent and human hours name the same sizes.

        Returns:
            GraphHours: The hours.

        Raises:
            SEGraphHoursSizesDiffer: If they name different sizes.
        """
        if set(self.agent) != set(self.human):
            raise SEGraphHoursSizesDiffer(
                f"The agent hours name the sizes {sorted(self.agent)} and the human hours {sorted(self.human)}.",  # noqa: E501
                "Give both the same sizes.",
            )
        return self
