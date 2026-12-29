from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.kind.kind import AreaKind
from hscaffold.model.module.ticket.schedule.setting.exception import (
    SEGanttSettingsDuplicateKind,
    SEGanttSettingsInvalidAreaKinds,
    SEGanttSettingsInvalidCalendarDays,
    SEGanttSettingsInvalidCalibrationMinTickets,
    SEGanttSettingsInvalidUnlockedLanes,
)


class GanttSettings(BaseModel):
    """The ``board-gantt`` section of ``conf/app.yaml`` (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        CALIBRATION_MIN_TICKETS_MIN (ClassVar[int]): The least value of ``calibration_min_tickets``.
        UNLOCKED_LANES_MIN (ClassVar[int]): The least value of ``unlocked_lanes``.
        CALENDAR_DAYS_MIN (ClassVar[int]): The least value of ``calendar_days``.
        calibration_min_tickets (int): The tickets a size needs before it is calibrated from its own median.
        unlocked_lanes (int): The number of lanes of the unlocked plan.
        calendar_days (int): The number of days the calendar covers.
        area_kinds (List[AreaKind]): The kinds of area, in the order they are matched.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    CALIBRATION_MIN_TICKETS_MIN: ClassVar[int] = 1
    UNLOCKED_LANES_MIN: ClassVar[int] = 1
    CALENDAR_DAYS_MIN: ClassVar[int] = 1

    calibration_min_tickets: int = Field(
        default=3,
        alias="calibration-min-tickets",
        description="The tickets a size needs before it is calibrated from its own median.",
    )
    unlocked_lanes: int = Field(
        default=6, alias="unlocked-lanes", description="The number of lanes of the unlocked plan."
    )
    calendar_days: int = Field(
        default=400, alias="calendar-days", description="The number of days the calendar covers."
    )
    area_kinds: List[AreaKind] = Field(
        default=[], alias="area-kinds", description="The kinds of area, in the order they are matched."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("calibration_min_tickets", mode="before")
    def validate_calibration_min_tickets(cls, value: JsonValue) -> int:
        """Check that ``calibration_min_tickets`` is an integer of 1 or more, or default it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number, or the default for ``None``.

        Raises:
            SEGanttSettingsInvalidCalibrationMinTickets: If the value is no integer of 1 or more.
        """
        if value is None:
            return int(cls.model_fields["calibration_min_tickets"].default)
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CALIBRATION_MIN_TICKETS_MIN:
            raise SEGanttSettingsInvalidCalibrationMinTickets(
                f"Invalid calibration_min_tickets: {value!r}.",  # noqa: E501
                "Must be an integer of 1 or more.",
            )
        return value

    @field_validator("unlocked_lanes", mode="before")
    def validate_unlocked_lanes(cls, value: JsonValue) -> int:
        """Check that ``unlocked_lanes`` is an integer of 1 or more, or default it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number, or the default for ``None``.

        Raises:
            SEGanttSettingsInvalidUnlockedLanes: If the value is no integer of 1 or more.
        """
        if value is None:
            return int(cls.model_fields["unlocked_lanes"].default)
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.UNLOCKED_LANES_MIN:
            raise SEGanttSettingsInvalidUnlockedLanes(
                f"Invalid unlocked_lanes: {value!r}.",  # noqa: E501
                "Must be an integer of 1 or more.",
            )
        return value

    @field_validator("calendar_days", mode="before")
    def validate_calendar_days(cls, value: JsonValue) -> int:
        """Check that ``calendar_days`` is an integer of 1 or more, or default it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number, or the default for ``None``.

        Raises:
            SEGanttSettingsInvalidCalendarDays: If the value is no integer of 1 or more.
        """
        if value is None:
            return int(cls.model_fields["calendar_days"].default)
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CALENDAR_DAYS_MIN:
            raise SEGanttSettingsInvalidCalendarDays(
                f"Invalid calendar_days: {value!r}.",  # noqa: E501
                "Must be an integer of 1 or more.",
            )
        return value

    @field_validator("area_kinds", mode="before")
    def validate_area_kinds(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``area_kinds`` is a list, or default it.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[JsonValue]: The list, empty for ``None``.

        Raises:
            SEGanttSettingsInvalidAreaKinds: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGanttSettingsInvalidAreaKinds(
                f"Invalid area_kinds: {value!r}.",  # noqa: E501
                "Must be a list of area kinds.",
            )
        return value

    @model_validator(mode="after")
    def validate_distinct_kinds(self) -> GanttSettings:  # noqa: N804
        """Check that no two area kinds have the same name.

        Returns:
            GanttSettings: The settings themselves.

        Raises:
            SEGanttSettingsDuplicateKind: If two entries have one kind.
        """
        kinds = [area.kind for area in self.area_kinds]
        if len(set(kinds)) != len(kinds):
            raise SEGanttSettingsDuplicateKind(
                f"Invalid area_kinds: {kinds!r}.",  # noqa: E501
                "Must name each kind once.",
            )
        return self
