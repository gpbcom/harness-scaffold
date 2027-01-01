from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule
from hscaffold.model.module.ticket.schedule.size.exception import (
    SESizeCalibrationInvalidEstimateH,
    SESizeCalibrationInvalidMedianH,
    SESizeCalibrationInvalidRule,
    SESizeCalibrationInvalidSize,
    SESizeCalibrationInvalidTickets,
)


class SizeCalibration(BaseModel):
    """One size of a calibration, as ``hours.calibration.sizes.<size>`` of the ticket graph (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        size (str): The name of the size.
        tickets (int): The number of tickets of this size that were measured.
        estimate_h (float): The estimated agent hours of the size.
        median_h (Optional[float]): The median of the measured hours, if any.
        rule (CalibrationRule): How the hours of the size were calibrated.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    size: str = Field(description="The name of the size.")
    tickets: int = Field(description="The number of tickets of this size that were measured.")
    estimate_h: float = Field(description="The estimated agent hours of the size.")
    median_h: Optional[float] = Field(default=None, description="The median of the measured hours, if any.")
    rule: CalibrationRule = Field(description="How the hours of the size were calibrated.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("size", mode="before")
    def validate_size(cls, value: JsonValue) -> str:
        """Check that ``size`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped size.

        Raises:
            SESizeCalibrationInvalidSize: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESizeCalibrationInvalidSize(
                f"Invalid size: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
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
            SESizeCalibrationInvalidTickets: If the value is no integer of 0 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SESizeCalibrationInvalidTickets(
                f"Invalid tickets: {value!r}.",  # noqa: E501
                "Must be an integer of 0 or more.",
            )
        return value

    @field_validator("estimate_h", mode="before")
    def validate_estimate_h(cls, value: JsonValue) -> float:
        """Check that ``estimate_h`` is a finite number of 0 or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The number.

        Raises:
            SESizeCalibrationInvalidEstimateH: If the value is no such number.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= float_info.max:
            raise SESizeCalibrationInvalidEstimateH(
                f"Invalid estimate_h: {value!r}.",  # noqa: E501
                "Must be a finite number of 0 or more.",
            )
        return float(value)

    @field_validator("median_h", mode="before")
    def validate_median_h(cls, value: JsonValue) -> Optional[float]:
        """Check that ``median_h`` is a finite number of 0 or more, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[float]: The number, or ``None``.

        Raises:
            SESizeCalibrationInvalidMedianH: If the value is no such number.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= float_info.max:
            raise SESizeCalibrationInvalidMedianH(
                f"Invalid median_h: {value!r}.",  # noqa: E501
                "Must be a finite number of 0 or more.",
            )
        return float(value)

    @field_validator("rule", mode="before")
    def validate_rule(cls, value: JsonValue) -> CalibrationRule:
        """Check that ``rule`` is a calibration rule.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CalibrationRule: The rule.

        Raises:
            SESizeCalibrationInvalidRule: If the value is no calibration rule.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text not in list(CalibrationRule):
            raise SESizeCalibrationInvalidRule(
                f"Invalid rule: {value!r}.",  # noqa: E501
                "Must be median or ratio.",
            )
        return CalibrationRule(text)
