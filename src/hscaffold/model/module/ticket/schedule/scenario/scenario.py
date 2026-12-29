from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.scenario.exception import (
    SEGraphScenarioInvalidLanes,
    SEGraphScenarioInvalidName,
    SEGraphScenarioInvalidReviewFactor,
)


class GraphScenario(BaseModel):
    """One scenario of the schedule, one triple of the graph's lanes (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        LANES_MIN (ClassVar[int]): The smallest number of lanes.
        REVIEW_FACTOR_MIN (ClassVar[float]): The bound the review factor must be greater than.
        name (str): The name of the scenario.
        lanes (int): The number of tickets worked at once.
        review_factor (float): The factor applied to the review hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    LANES_MIN: ClassVar[int] = 1
    REVIEW_FACTOR_MIN: ClassVar[float] = 0.0

    name: str = Field(description="The name of the scenario.")
    lanes: int = Field(description="The number of tickets worked at once.")
    review_factor: float = Field(description="The factor applied to the review hours.")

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
            SEGraphScenarioInvalidName: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEGraphScenarioInvalidName(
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
            SEGraphScenarioInvalidLanes: If the value is no such integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LANES_MIN:
            raise SEGraphScenarioInvalidLanes(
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
            SEGraphScenarioInvalidReviewFactor: If the value is no such number.
        """
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.REVIEW_FACTOR_MIN < value <= float_info.max
        ):
            raise SEGraphScenarioInvalidReviewFactor(
                f"Invalid review_factor: {value!r}.",  # noqa: E501
                f"Must be a finite number greater than {cls.REVIEW_FACTOR_MIN}.",
            )
        return float(value)
