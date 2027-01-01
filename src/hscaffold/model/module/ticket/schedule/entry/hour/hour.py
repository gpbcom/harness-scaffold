from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.entry.hour.exception import (
    SEHourEntryInvalidHoursH,
    SEHourEntryInvalidKey,
)


class HourEntry(BaseModel):
    """One named number of hours, where a model would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        HOURS_H_MIN (ClassVar[float]): The fewest hours.
        key (str): The name of the entry, never empty.
        hours_h (float): The hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    HOURS_H_MIN: ClassVar[float] = 0.0

    key: str = Field(description="The name of the entry.")
    hours_h: float = Field(description="The hours under the name.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SEHourEntryInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SEHourEntryInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("hours_h", mode="before")
    def validate_hours_h(cls, value: JsonValue) -> float:
        """Check that ``hours_h`` is a finite number of at least ``HOURS_H_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The hours.

        Raises:
            SEHourEntryInvalidHoursH: If the value is a bool, is no finite number or is below ``HOURS_H_MIN``.
        """
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.HOURS_H_MIN <= value <= float_info.max
        ):
            raise SEHourEntryInvalidHoursH(
                f"Invalid hours_h: {value!r}.",  # noqa: E501
                f"Must be a finite number of at least {cls.HOURS_H_MIN}.",
            )
        return float(value)
