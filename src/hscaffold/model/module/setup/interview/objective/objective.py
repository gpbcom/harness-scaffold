from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.objective.enums import ObjectiveBand
from hscaffold.model.module.setup.interview.objective.exception import (
    SEInterviewObjectiveInvalidBand,
    SEInterviewObjectiveInvalidName,
    SEInterviewObjectiveInvalidScaled,
    SEInterviewObjectiveNoValue,
)


class InterviewObjective(InterviewModel):
    """One objective of the product, stated in up to three bands (BR-F11-08).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The name of the objective.
        passable (Optional[str]): The value of the passable band.
        good (Optional[str]): The value of the good band.
        excellent (Optional[str]): The value of the excellent band.
        scaled (bool): False for an objective with no scale, such as a yes or no, which has one value.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: str = Field(description="The name of the objective.")
    passable: Optional[str] = Field(default=None, description="The value of the passable band.")
    good: Optional[str] = Field(default=None, description="The value of the good band.")
    excellent: Optional[str] = Field(default=None, description="The value of the excellent band.")
    scaled: bool = Field(default=True, description="False for an objective with no scale, which has one value.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEInterviewObjectiveInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewObjectiveInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("passable", "good", "excellent", mode="before")
    def validate_band(cls, value: JsonValue) -> Optional[str]:
        """Check that a band is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEInterviewObjectiveInvalidBand: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewObjectiveInvalidBand(f"Invalid band: {value!r}.", "Must be a non-empty string, or None.")
        return text

    @field_validator("scaled", mode="before")
    def validate_scaled(cls, value: JsonValue) -> bool:
        """Check that ``scaled`` is a bool, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEInterviewObjectiveInvalidScaled: If the value is no bool.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SEInterviewObjectiveInvalidScaled(f"Invalid scaled: {value!r}.", "Must be a bool.")
        return value

    @model_validator(mode="after")
    def validate_value(self) -> InterviewObjective:  # noqa: N804
        """Check that at least one band has a value.

        Returns:
            InterviewObjective: The objective, unchanged.

        Raises:
            SEInterviewObjectiveNoValue: If no band has a value.
        """
        if all(self.value(band) is None for band in ObjectiveBand):
            raise SEInterviewObjectiveNoValue(
                f"Invalid objective: {self.name!r} has no value.", "Must have a value in at least one band."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def value(self, band: ObjectiveBand) -> Optional[str]:
        """Give the value of one band.

        Args:
            band (ObjectiveBand): The band asked.

        Returns:
            Optional[str]: The value of the band, or ``None``.
        """
        match band:
            case ObjectiveBand.PASSABLE:
                return self.passable
            case ObjectiveBand.GOOD:
                return self.good
            case ObjectiveBand.EXCELLENT:
                return self.excellent
