from __future__ import annotations

# Standard library imports
import re
from sys import float_info
from typing import ClassVar, Dict

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.calibration.exception import (
    SECalibrationInvalidAgent,
    SECalibrationInvalidEstimatedH,
    SECalibrationInvalidMeasuredH,
    SECalibrationInvalidPhase,
    SECalibrationInvalidRatio,
    SECalibrationInvalidSizes,
    SECalibrationInvalidTickets,
)
from hscaffold.model.module.ticket.schedule.size.size import SizeCalibration


class Calibration(BaseModel):
    """The agent hours of each size calibrated from the time measured in one phase (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        PHASE_PATTERN (ClassVar[str]): The shape of a phase, as ``P0``.
        phase (str): The phase the time was measured in.
        tickets (int): The number of tickets measured.
        measured_h (float): The hours measured.
        estimated_h (float): The hours estimated for the same tickets.
        ratio (float): The measured hours over the estimated hours.
        sizes (Dict[str, SizeCalibration]): The calibration of each size.
        agent (Dict[str, float]): The new agent hours of each size.

    Notes:
        ``agent`` holds the new agent hours. The graph's ``hours.calibration`` holds every field but ``agent``, which is
        ``model_dump(mode="json", exclude={"agent"})``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"

    phase: str = Field(description="The phase the time was measured in, as P0.")
    tickets: int = Field(description="The number of tickets measured.")
    measured_h: float = Field(description="The hours measured.")
    estimated_h: float = Field(description="The hours estimated for the same tickets.")
    ratio: float = Field(description="The measured hours over the estimated hours.")
    sizes: Dict[str, SizeCalibration] = Field(description="The calibration of each size.")
    agent: Dict[str, float] = Field(default={}, description="The new agent hours of each size.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("phase", mode="before")
    def validate_phase(cls, value: JsonValue) -> str:
        """Check that ``phase`` names a phase and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped phase.

        Raises:
            SECalibrationInvalidPhase: If the value does not match ``PHASE_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PHASE_PATTERN, text):
            raise SECalibrationInvalidPhase(
                f"Invalid phase: {value!r}.",  # noqa: E501
                "Must be P and a number.",
            )
        return text

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: JsonValue) -> int:
        """Check that ``tickets`` is an integer of 0 or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECalibrationInvalidTickets: If the value is no integer of 0 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SECalibrationInvalidTickets(
                f"Invalid tickets: {value!r}.",  # noqa: E501
                "Must be an integer of 0 or more.",
            )
        return value

    @field_validator("measured_h", mode="before")
    def validate_measured_h(cls, value: JsonValue) -> float:
        """Check that ``measured_h`` is a finite number of 0 or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The number.

        Raises:
            SECalibrationInvalidMeasuredH: If the value is no such number.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= float_info.max:
            raise SECalibrationInvalidMeasuredH(
                f"Invalid measured_h: {value!r}.",  # noqa: E501
                "Must be a finite number of 0 or more.",
            )
        return float(value)

    @field_validator("estimated_h", mode="before")
    def validate_estimated_h(cls, value: JsonValue) -> float:
        """Check that ``estimated_h`` is a finite number of 0 or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The number.

        Raises:
            SECalibrationInvalidEstimatedH: If the value is no such number.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= float_info.max:
            raise SECalibrationInvalidEstimatedH(
                f"Invalid estimated_h: {value!r}.",  # noqa: E501
                "Must be a finite number of 0 or more.",
            )
        return float(value)

    @field_validator("ratio", mode="before")
    def validate_ratio(cls, value: JsonValue) -> float:
        """Check that ``ratio`` is a finite number of 0 or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The number.

        Raises:
            SECalibrationInvalidRatio: If the value is no such number.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= float_info.max:
            raise SECalibrationInvalidRatio(
                f"Invalid ratio: {value!r}.",  # noqa: E501
                "Must be a finite number of 0 or more.",
            )
        return float(value)

    @field_validator("sizes", mode="before")
    def validate_sizes(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``sizes`` is a mapping of distinct non-empty names and strip them.

        Args:
            value (JsonValue): The raw mapping.

        Returns:
            Dict[str, JsonValue]: The mapping with stripped keys.

        Raises:
            SECalibrationInvalidSizes: If the value is no mapping or a name is empty or repeated.
        """
        entries = value if isinstance(value, dict) else {}
        names = [name.strip() for name in entries if isinstance(name, str) and name.strip()]
        if not isinstance(value, dict) or len(set(names)) != len(value):
            raise SECalibrationInvalidSizes(
                f"Invalid sizes: {value!r}.",  # noqa: E501
                "Must be a mapping of distinct non-empty sizes.",
            )
        return dict(zip(names, entries.values(), strict=True))

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``agent`` maps distinct non-empty names to hours, or default it.

        Args:
            value (JsonValue): The raw mapping.

        Returns:
            Dict[str, JsonValue]: The mapping with stripped keys, empty for ``None``.

        Raises:
            SECalibrationInvalidAgent: If the value is no mapping of distinct non-empty names to such numbers.
        """
        if value is None:
            return {}
        entries = value if isinstance(value, dict) else {}
        names = [name.strip() for name in entries if isinstance(name, str) and name.strip()]
        if (
            not isinstance(value, dict)
            or len(set(names)) != len(value)
            or any(
                isinstance(hours, bool) or not isinstance(hours, (int, float)) or not 0 <= hours <= float_info.max
                for hours in entries.values()
            )
        ):
            raise SECalibrationInvalidAgent(
                f"Invalid agent: {value!r}.",  # noqa: E501
                "Must be a mapping of distinct non-empty sizes to finite numbers of 0 or more.",
            )
        return dict(zip(names, entries.values(), strict=True))
