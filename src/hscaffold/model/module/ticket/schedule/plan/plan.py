from __future__ import annotations

# Standard library imports
import re
from datetime import date, datetime
from sys import float_info
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    ValidationInfo,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import SEInvalidCountEntryException
from hscaffold.model.core.entry.listing.exception import SEInvalidListEntryException
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.entry.hour.exception import SEInvalidHourEntryException
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.plan.exception import (
    SERoadmapPlanInvalidAreas,
    SERoadmapPlanInvalidAsOf,
    SERoadmapPlanInvalidCalendar,
    SERoadmapPlanInvalidGraph,
    SERoadmapPlanInvalidPhases,
    SERoadmapPlanInvalidRanksH,
    SERoadmapPlanInvalidRows,
    SERoadmapPlanInvalidSchedules,
    SERoadmapPlanInvalidTickets,
    SERoadmapPlanInvalidUnlocked,
    SERoadmapPlanInvalidWaves,
    SERoadmapPlanUnknownTicket,
)
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule


class RoadmapPlan(BaseModel):
    """The parallel plan of the roadmap, what the plan page and the Gantt chart draw (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket id, as ``T0.01``.
        DATE_PATTERN (ClassVar[str]): The shape of an ISO date, ``YYYY-MM-DD``.
        RANKS_H_MIN (ClassVar[float]): The smallest rank.
        WAVES_MIN (ClassVar[int]): The first wave.
        as_of (date): The day the schedule starts.
        graph (TicketGraph): The ticket graph the plan was computed from.
        rows (List[RoadmapTicketRow]): The ticket rows of the roadmap.
        phases (List[str]): The titles of the phases, in phase order.
        merged (List[str]): The ids of the merged tickets.
        software (List[str]): The ids of the software tickets.
        field (List[str]): The ids of the tickets that wait on the field.
        critical (List[str]): The ids of the tickets of the critical path.
        areas (List[ListEntry]): The areas of each ticket, by id.
        ranks_h (List[HourEntry]): The rank of each ticket, in hours, by id.
        waves (List[CountEntry]): The wave of each ticket, by id.
        schedules (List[ScenarioSchedule]): The schedule of each scenario.
        unlocked (ScenarioSchedule): The schedule with no limit of lanes.
        calendar (List[str]): The working days, as ISO dates.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    DATE_PATTERN: ClassVar[str] = r"^\d{4}-\d{2}-\d{2}$"
    RANKS_H_MIN: ClassVar[float] = 0.0
    WAVES_MIN: ClassVar[int] = 1

    as_of: date = Field(description="The day the schedule starts.")
    graph: TicketGraph = Field(description="The ticket graph the plan was computed from.")
    rows: List[RoadmapTicketRow] = Field(description="The ticket rows of the roadmap.")
    phases: List[str] = Field(description="The titles of the phases, in phase order.")
    merged: List[str] = Field(default=[], description="The ids of the merged tickets.")
    software: List[str] = Field(default=[], description="The ids of the software tickets.")
    field: List[str] = Field(default=[], description="The ids of the tickets that wait on the field.")
    critical: List[str] = Field(default=[], description="The ids of the tickets of the critical path.")
    areas: List[ListEntry] = Field(default=[], description="The areas of each ticket, by id.")
    ranks_h: List[HourEntry] = Field(default=[], description="The rank of each ticket, in hours, by id.")
    waves: List[CountEntry] = Field(default=[], description="The wave of each ticket, by id.")
    schedules: List[ScenarioSchedule] = Field(description="The schedule of each scenario.")
    unlocked: ScenarioSchedule = Field(description="The schedule with no limit of lanes.")
    calendar: List[str] = Field(description="The working days, as ISO dates.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("as_of", mode="before")
    def validate_as_of(cls, value: Union[JsonValue, date]) -> date:
        """Check that ``as_of`` is a date or an ISO date string.

        Args:
            value (Union[JsonValue, date]): The raw input.

        Returns:
            date: The day.

        Raises:
            SERoadmapPlanInvalidAsOf: If the value is neither.
        """
        if isinstance(value, date) and not isinstance(value, datetime):
            return value
        text = value.strip() if isinstance(value, str) else ""
        if re.fullmatch(cls.DATE_PATTERN, text, re.ASCII):
            try:
                return date.fromisoformat(text)
            except ValueError as error:
                raise SERoadmapPlanInvalidAsOf(
                    f"Invalid as_of: {value!r}.",  # noqa: E501
                    "Must be a date that exists.",
                ) from error
        raise SERoadmapPlanInvalidAsOf(
            f"Invalid as_of: {value!r}.",  # noqa: E501
            "Must be a date or a string YYYY-MM-DD.",
        )

    @field_validator("graph", mode="before")
    def validate_graph(cls, value: Union[JsonValue, TicketGraph]) -> Union[JsonValue, TicketGraph]:
        """Check that ``graph`` is a ticket graph or a mapping.

        Args:
            value (Union[JsonValue, TicketGraph]): The raw input.

        Returns:
            Union[JsonValue, TicketGraph]: The input, which Pydantic then validates.

        Raises:
            SERoadmapPlanInvalidGraph: If the value is neither.
        """
        if not isinstance(value, (dict, TicketGraph)):
            raise SERoadmapPlanInvalidGraph(
                f"Invalid graph: {value!r}.",  # noqa: E501
                "Must be a ticket graph or a mapping.",
            )
        return value

    @field_validator("rows", mode="before")
    def validate_rows(cls, value: Union[JsonValue, List[RoadmapTicketRow]]) -> Union[JsonValue, List[RoadmapTicketRow]]:
        """Check that ``rows`` is a list of ticket rows or mappings.

        Args:
            value (Union[JsonValue, List[RoadmapTicketRow]]): The raw input.

        Returns:
            Union[JsonValue, List[RoadmapTicketRow]]: The input, which Pydantic then validates.

        Raises:
            SERoadmapPlanInvalidRows: If the value is no such list.
        """
        if not isinstance(value, list) or not all(isinstance(row, (dict, RoadmapTicketRow)) for row in value):
            raise SERoadmapPlanInvalidRows(
                f"Invalid rows: {value!r}.",  # noqa: E501
                "Must be a list of ticket rows.",
            )
        return value

    @field_validator("phases", mode="before")
    def validate_phases(cls, value: JsonValue) -> List[str]:
        """Check that ``phases`` is a non-empty list of titles and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped titles, in their order.

        Raises:
            SERoadmapPlanInvalidPhases: If the value is no such list.
        """
        entries = value if isinstance(value, list) else []
        titles = [entry.strip() for entry in entries if isinstance(entry, str) and entry.strip()]
        if not entries or len(titles) != len(entries):
            raise SERoadmapPlanInvalidPhases(
                f"Invalid phases: {value!r}.",  # noqa: E501
                "Must be a non-empty list of phase titles.",
            )
        return titles

    @field_validator("merged", "software", "field", "critical", mode="before")
    def validate_tickets(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that a list of tickets holds ticket ids and strip them.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being checked.

        Returns:
            List[str]: The stripped ids, empty for ``None``.

        Raises:
            SERoadmapPlanInvalidTickets: If the value is no list of ticket ids.
        """
        if value is None:
            return []
        entries = value if isinstance(value, list) else []
        items = [entry.strip() for entry in entries if isinstance(entry, str)]
        items = [item for item in items if re.fullmatch(cls.ID_PATTERN, item, re.ASCII)]
        if not isinstance(value, list) or len(items) != len(entries):
            raise SERoadmapPlanInvalidTickets(
                f"Invalid {info.field_name}: {value!r}.",  # noqa: E501
                "Must be a list of ticket ids, as T0.01.",
            )
        return items

    @field_validator("areas", mode="before")
    def validate_areas(cls, value: Union[JsonValue, List[ListEntry]]) -> List[ListEntry]:
        """Read ``areas``, ticket ids to lists of strings, from a mapping or a list, and strip them.

        Args:
            value (Union[JsonValue, List[ListEntry]]): The raw input.

        Returns:
            List[ListEntry]: The areas by id, empty for ``None``.

        Raises:
            SERoadmapPlanInvalidAreas: If the value has another shape.
        """
        if value is None:
            return []
        refusal = SERoadmapPlanInvalidAreas(
            f"Invalid areas: {value!r}.",  # noqa: E501
            "Must be a mapping of ticket ids to lists of strings.",
        )
        if isinstance(value, list):
            try:
                given = [ListEntry.model_validate(item) for item in value]
            except (SEInvalidListEntryException, ValidationError) as error:
                raise refusal from error
            if len({entry.key for entry in given}) != len(given):
                raise refusal
            value = {entry.key: entry.model_dump()["values"] for entry in given}
        entries = value if isinstance(value, dict) else {}
        areas = {
            key: [area.strip() for area in items if isinstance(area, str)]
            for key, items in entries.items()
            if re.fullmatch(cls.ID_PATTERN, key, re.ASCII)
            and isinstance(items, list)
            and all(isinstance(area, str) for area in items)
        }
        if not isinstance(value, dict) or len(areas) != len(entries):
            raise refusal
        return [ListEntry(key=key, values=items) for key, items in areas.items()]

    @field_validator("ranks_h", mode="before")
    def validate_ranks_h(cls, value: Union[JsonValue, List[HourEntry]]) -> List[HourEntry]:
        """Read ``ranks_h``, ticket ids to finite numbers of ``RANKS_H_MIN`` or more, from a mapping or a list.

        Args:
            value (Union[JsonValue, List[HourEntry]]): The raw input.

        Returns:
            List[HourEntry]: The ranks by id, empty for ``None``.

        Raises:
            SERoadmapPlanInvalidRanksH: If the value has another shape.
        """
        if value is None:
            return []
        refusal = SERoadmapPlanInvalidRanksH(
            f"Invalid ranks_h: {value!r}.",  # noqa: E501
            f"Must be a mapping of ticket ids to finite numbers of {cls.RANKS_H_MIN} or more.",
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
        ranks = {
            key: float(rank)
            for key, rank in entries.items()
            if re.fullmatch(cls.ID_PATTERN, key, re.ASCII)
            and isinstance(rank, (int, float))
            and not isinstance(rank, bool)
            and cls.RANKS_H_MIN <= rank <= float_info.max
        }
        if not isinstance(value, dict) or len(ranks) != len(entries):
            raise refusal
        return [HourEntry(key=key, hours_h=rank) for key, rank in ranks.items()]

    @field_validator("waves", mode="before")
    def validate_waves(cls, value: Union[JsonValue, List[CountEntry]]) -> List[CountEntry]:
        """Read ``waves``, ticket ids to integers of ``WAVES_MIN`` or more, from a mapping or a list.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            List[CountEntry]: The waves by id, empty for ``None``.

        Raises:
            SERoadmapPlanInvalidWaves: If the value has another shape.
        """
        if value is None:
            return []
        refusal = SERoadmapPlanInvalidWaves(
            f"Invalid waves: {value!r}.",  # noqa: E501
            f"Must be a mapping of ticket ids to integers of {cls.WAVES_MIN} or more.",
        )
        if isinstance(value, list):
            try:
                given = [CountEntry.model_validate(item) for item in value]
            except (SEInvalidCountEntryException, ValidationError) as error:
                raise refusal from error
            if len({entry.key for entry in given}) != len(given):
                raise refusal
            value = {entry.key: entry.count for entry in given}
        entries = value if isinstance(value, dict) else {}
        waves = {
            key: wave
            for key, wave in entries.items()
            if re.fullmatch(cls.ID_PATTERN, key, re.ASCII)
            and isinstance(wave, int)
            and not isinstance(wave, bool)
            and wave >= cls.WAVES_MIN
        }
        if not isinstance(value, dict) or len(waves) != len(entries):
            raise refusal
        return [CountEntry(key=key, count=wave) for key, wave in waves.items()]

    @field_validator("schedules", mode="before")
    def validate_schedules(
        cls, value: Union[JsonValue, List[ScenarioSchedule]]
    ) -> Union[JsonValue, List[ScenarioSchedule]]:
        """Check that ``schedules`` is a non-empty list of schedules or mappings.

        Args:
            value (Union[JsonValue, List[ScenarioSchedule]]): The raw input.

        Returns:
            Union[JsonValue, List[ScenarioSchedule]]: The input, which Pydantic then validates.

        Raises:
            SERoadmapPlanInvalidSchedules: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or not value
            or not all(isinstance(schedule, (dict, ScenarioSchedule)) for schedule in value)
        ):
            raise SERoadmapPlanInvalidSchedules(
                f"Invalid schedules: {value!r}.",  # noqa: E501
                "Must be a non-empty list of scenario schedules.",
            )
        return value

    @field_validator("unlocked", mode="before")
    def validate_unlocked(cls, value: Union[JsonValue, ScenarioSchedule]) -> Union[JsonValue, ScenarioSchedule]:
        """Check that ``unlocked`` is a schedule or a mapping.

        Args:
            value (Union[JsonValue, ScenarioSchedule]): The raw input.

        Returns:
            Union[JsonValue, ScenarioSchedule]: The input, which Pydantic then validates.

        Raises:
            SERoadmapPlanInvalidUnlocked: If the value is neither.
        """
        if not isinstance(value, (dict, ScenarioSchedule)):
            raise SERoadmapPlanInvalidUnlocked(
                f"Invalid unlocked: {value!r}.",  # noqa: E501
                "Must be a scenario schedule.",
            )
        return value

    @field_validator("calendar", mode="before")
    def validate_calendar(cls, value: JsonValue) -> List[str]:
        """Check that ``calendar`` is a non-empty list of ISO dates and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped dates, in their order.

        Raises:
            SERoadmapPlanInvalidCalendar: If the value is no such list or a date does not exist.
        """
        entries = value if isinstance(value, list) else []
        days = [entry.strip() for entry in entries if isinstance(entry, str)]
        days = [day for day in days if re.fullmatch(cls.DATE_PATTERN, day, re.ASCII)]
        if not entries or len(days) != len(entries):
            raise SERoadmapPlanInvalidCalendar(
                f"Invalid calendar: {value!r}.",  # noqa: E501
                "Must be a non-empty list of dates YYYY-MM-DD.",
            )
        try:
            return [date.fromisoformat(day).isoformat() for day in days]
        except ValueError as error:
            raise SERoadmapPlanInvalidCalendar(
                f"Invalid calendar: {value!r}.",  # noqa: E501
                "Must hold dates that exist.",
            ) from error

    @model_validator(mode="after")
    def validate_known_tickets(self) -> RoadmapPlan:  # noqa: N804
        """Check that every ticket the plan names is a ticket of the graph.

        Returns:
            RoadmapPlan: The plan.

        Raises:
            SERoadmapPlanUnknownTicket: If a list or a mapping names another ticket.
        """
        named = set(self.merged).union(
            self.software,
            self.field,
            self.critical,
            (entry.key for entry in self.areas),
            (entry.key for entry in self.ranks_h),
            (entry.key for entry in self.waves),
        )
        unknown = sorted(named - {ticket.id for ticket in self.graph.tickets})
        if unknown:
            raise SERoadmapPlanUnknownTicket(
                f"The plan names tickets the graph does not hold: {unknown}.",  # noqa: E501
                "Name tickets of graph.tickets only.",
            )
        return self

    @field_serializer("areas")
    def serialize_areas(self, areas: List[ListEntry]) -> Dict[str, List[str]]:
        """Write ``areas`` back as the mapping of ticket id to areas.

        Args:
            areas (List[ListEntry]): The entries.

        Returns:
            Dict[str, List[str]]: The mapping, in the list's order.
        """
        return {entry.key: entry.values for entry in areas}

    @field_serializer("ranks_h")
    def serialize_ranks_h(self, ranks_h: List[HourEntry]) -> Dict[str, float]:
        """Write ``ranks_h`` back as the mapping of ticket id to rank.

        Args:
            ranks_h (List[HourEntry]): The entries.

        Returns:
            Dict[str, float]: The mapping, in the list's order.
        """
        return {entry.key: entry.hours_h for entry in ranks_h}

    @field_serializer("waves")
    def serialize_waves(self, waves: List[CountEntry]) -> Dict[str, int]:
        """Write ``waves`` back as the mapping of ticket id to wave.

        Args:
            waves (List[CountEntry]): The entries.

        Returns:
            Dict[str, int]: The mapping, in the list's order.
        """
        return {entry.key: entry.count for entry in waves}
