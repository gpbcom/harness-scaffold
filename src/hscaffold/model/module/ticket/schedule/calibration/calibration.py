from __future__ import annotations

# Standard library imports
import re
from sys import float_info
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializationInfo,
    ValidationError,
    field_serializer,
    field_validator,
)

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
from hscaffold.model.module.ticket.schedule.entry.hour.exception import SEInvalidHourEntryException
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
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
        sizes (List[SizeCalibration]): The calibration of each size.
        agent (List[HourEntry]): The new agent hours of each size.

    Notes:
        ``agent`` holds the new agent hours. The graph's ``hours.calibration`` holds every field but ``agent``, which is
        ``model_dump(mode="json", exclude={"agent"})``.
        ``sizes`` and ``agent`` are read from and written back as mappings of size to value (D66).
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"

    phase: str = Field(description="The phase the time was measured in, as P0.")
    tickets: int = Field(description="The number of tickets measured.")
    measured_h: float = Field(description="The hours measured.")
    estimated_h: float = Field(description="The hours estimated for the same tickets.")
    ratio: float = Field(description="The measured hours over the estimated hours.")
    sizes: List[SizeCalibration] = Field(description="The calibration of each size.")
    agent: List[HourEntry] = Field(default=[], description="The new agent hours of each size.")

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
    def validate_sizes(cls, value: Union[JsonValue, List[SizeCalibration]]) -> List[Union[JsonValue, SizeCalibration]]:
        """Read ``sizes`` from a mapping of size to calibration or from a list, each size once.

        Args:
            value (Union[JsonValue, List[SizeCalibration]]): The raw input.

        Returns:
            List[Union[JsonValue, SizeCalibration]]: The calibrations, each holding its size, in their order.

        Raises:
            SECalibrationInvalidSizes: If the value is no mapping or list, or a size is empty or repeated.
        """
        refusal = SECalibrationInvalidSizes(
            f"Invalid sizes: {value!r}.",  # noqa: E501
            "Must be a mapping of distinct non-empty sizes.",
        )
        if isinstance(value, list) and all(isinstance(item, (dict, SizeCalibration)) for item in value):
            given = [SizeCalibration.model_validate(item) for item in value]
            if len({entry.size for entry in given}) != len(given):
                raise refusal
            return [*given]
        if not isinstance(value, dict):
            raise refusal
        names = [name.strip() for name in value if isinstance(name, str) and name.strip()]
        if len(set(names)) != len(value):
            raise refusal
        entries: List[Union[JsonValue, SizeCalibration]] = []
        for name, item in zip(names, value.values(), strict=True):
            if not isinstance(item, dict) or "size" in item:
                raise refusal
            entries.append({**item, "size": name})
        return entries

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: Union[JsonValue, List[HourEntry]]) -> List[HourEntry]:
        """Read ``agent`` from a mapping of size to hours or from a list, each size once, or default it.

        Args:
            value (Union[JsonValue, List[HourEntry]]): The raw input.

        Returns:
            List[HourEntry]: The hours of each stripped size, empty for ``None``.

        Raises:
            SECalibrationInvalidAgent: If the value is no mapping or list of distinct non-empty sizes to such numbers.
        """
        if value is None:
            return []
        refusal = SECalibrationInvalidAgent(
            f"Invalid agent: {value!r}.",  # noqa: E501
            "Must be a mapping of distinct non-empty sizes to finite numbers of 0 or more.",
        )
        if isinstance(value, list):
            try:
                given = [HourEntry.model_validate(item) for item in value]
            except (SEInvalidHourEntryException, ValidationError) as error:
                raise refusal from error
            if len({entry.key for entry in given}) != len(given):
                raise refusal
            value = {entry.key: entry.hours_h for entry in given}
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
            raise refusal
        return [
            HourEntry.model_validate({"key": name, "hours_h": hours})
            for name, hours in zip(names, entries.values(), strict=True)
        ]

    @field_serializer("sizes")
    def serialize_sizes(
        self, sizes: List[SizeCalibration], info: SerializationInfo
    ) -> Dict[str, Dict[str, Union[int, float, str, None]]]:
        """Write ``sizes`` back as the mapping of size to calibration.

        Args:
            sizes (List[SizeCalibration]): The calibrations.
            info (``SerializationInfo``): Holds the mode and the aliases of the call.

        Returns:
            Dict[str, Dict[str, Union[int, float, str, None]]]: Each calibration without its size, in the list's order.
        """
        return {
            entry.size: entry.model_dump(mode=info.mode, by_alias=info.by_alias, exclude={"size"}) for entry in sizes
        }

    @field_serializer("agent")
    def serialize_agent(self, agent: List[HourEntry]) -> Dict[str, float]:
        """Write ``agent`` back as the mapping of size to hours.

        Args:
            agent (List[HourEntry]): The entries.

        Returns:
            Dict[str, float]: The mapping, in the list's order.
        """
        return {entry.key: entry.hours_h for entry in agent}
