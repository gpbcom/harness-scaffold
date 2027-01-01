from __future__ import annotations

# Standard library imports
import re
from datetime import date
from typing import ClassVar, Dict, List, Optional, Union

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
    model_validator,
)

# First-party imports
from hscaffold.model.module.ticket.schedule.external.exception import SEInvalidExternalGroupException
from hscaffold.model.module.ticket.schedule.external.external import ExternalGroup
from hscaffold.model.module.ticket.schedule.graph.exception import (
    SETicketGraphDuplicateScenario,
    SETicketGraphInvalidAbout,
    SETicketGraphInvalidExternalItems,
    SETicketGraphInvalidHours,
    SETicketGraphInvalidLanes,
    SETicketGraphInvalidTickets,
    SETicketGraphUnknownPrerequisite,
    SETicketGraphUnknownSize,
)
from hscaffold.model.module.ticket.schedule.hour.hour import GraphHours
from hscaffold.model.module.ticket.schedule.node.node import GraphTicket
from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario


class TicketGraph(BaseModel):
    """The ticket graph of the roadmap, ``phases/gantt/ticket-graph.json`` (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket ID, as ``T0.01``.
        about (Optional[str]): What the graph is.
        hours (GraphHours): The hours of each size.
        lanes (List[GraphScenario]): The scenarios of the schedule.
        external_items (List[ExternalGroup]): The external items of each group.
        tickets (List[GraphTicket]): The tickets, in the graph's order.

    Notes:
        The keys are read as the roadmap writes them, and a scenario as the triple ``[name, lanes, review_factor]``.
        ``external_items`` and ``tickets`` are read from and written back as mappings by group and by ID (D66).
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    about: Optional[str] = Field(default=None, description="What the graph is.")
    hours: GraphHours = Field(description="The hours of each size.")
    lanes: List[GraphScenario] = Field(description="The scenarios of the schedule.")
    external_items: List[ExternalGroup] = Field(default=[], description="The external items of each group.")
    tickets: List[GraphTicket] = Field(description="The tickets, in the graph's order.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("about", mode="before")
    def validate_about(cls, value: JsonValue) -> Optional[str]:
        """Check that ``about`` is absent or a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SETicketGraphInvalidAbout: If the value is no string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SETicketGraphInvalidAbout(
                f"Invalid about: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value.strip()

    @field_validator("hours", mode="before")
    def validate_hours(cls, value: Union[JsonValue, GraphHours]) -> Union[JsonValue, GraphHours]:
        """Check that ``hours`` is the hours of the graph or a mapping.

        Args:
            value (Union[JsonValue, GraphHours]): The raw input.

        Returns:
            Union[JsonValue, GraphHours]: The input, which Pydantic then validates.

        Raises:
            SETicketGraphInvalidHours: If the value is neither.
        """
        if not isinstance(value, (dict, GraphHours)):
            raise SETicketGraphInvalidHours(
                f"Invalid hours: {value!r}.",  # noqa: E501
                "Must be a mapping with agent, human and per_day.",
            )
        return value

    @field_validator("lanes", mode="before")
    def validate_lanes(cls, value: JsonValue) -> List[Union[JsonValue, GraphScenario]]:
        """Check that ``lanes`` is a non-empty list of scenarios and name the parts of each triple.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[Union[JsonValue, GraphScenario]]: The scenarios as mappings or models.

        Raises:
            SETicketGraphInvalidLanes: If the value is no non-empty list of triples, mappings or scenarios.
        """
        entries = value if isinstance(value, list) else []
        if not entries or not all(
            isinstance(entry, (dict, GraphScenario)) or (isinstance(entry, list) and len(entry) == 3)
            for entry in entries
        ):
            raise SETicketGraphInvalidLanes(
                f"Invalid lanes: {value!r}.",  # noqa: E501
                "Must be a non-empty list of [name, lanes, review_factor] triples.",
            )
        return [
            dict(zip(("name", "lanes", "review_factor"), entry, strict=True)) if isinstance(entry, list) else entry
            for entry in entries
        ]

    @field_validator("external_items", mode="before")
    def validate_external_items(cls, value: Union[JsonValue, List[ExternalGroup]]) -> List[ExternalGroup]:
        """Read ``external_items``, groups to lists of lists of strings, from a mapping or a list, or default it.

        Args:
            value (Union[JsonValue, List[ExternalGroup]]): The raw input.

        Returns:
            List[ExternalGroup]: The stripped groups, empty for ``None``.

        Raises:
            SETicketGraphInvalidExternalItems: If the value has another shape or holds an empty string.
        """
        if value is None:
            return []
        refusal = SETicketGraphInvalidExternalItems(
            f"Invalid external_items: {value!r}.",  # noqa: E501
            "Must be a mapping of groups to lists of lists of non-empty strings.",
        )
        if isinstance(value, list):
            try:
                given = [ExternalGroup.model_validate(item) for item in value]
            except (SEInvalidExternalGroupException, ValidationError) as error:
                raise refusal from error
            if len({entry.key for entry in given}) != len(given):
                raise refusal
            value = {entry.key: entry.model_dump()["items"] for entry in given}
        entries = value if isinstance(value, dict) else {}
        items: Dict[str, List[List[str]]] = {}
        refused = not isinstance(value, dict)
        for group, rows in entries.items():
            name = group.strip() if isinstance(group, str) else ""
            lists = [row for row in rows if isinstance(row, list)] if isinstance(rows, list) else []
            texts = [[text.strip() for text in row if isinstance(text, str) and text.strip()] for row in lists]
            whole = isinstance(rows, list) and len(lists) == len(rows)
            whole = whole and all(len(kept) == len(row) for kept, row in zip(texts, lists, strict=True))
            refused = refused or not whole or not name or name in items
            items[name] = texts
        if refused:
            raise refusal
        return [ExternalGroup(key=name, items=texts) for name, texts in items.items()]

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: Union[JsonValue, List[GraphTicket]]) -> List[Union[JsonValue, GraphTicket]]:
        """Read ``tickets`` from a non-empty mapping of ticket ID to ticket or from a list, each ID once.

        Args:
            value (Union[JsonValue, List[GraphTicket]]): The raw input.

        Returns:
            List[Union[JsonValue, GraphTicket]]: The tickets, each holding its ID, in their order.

        Raises:
            SETicketGraphInvalidTickets: If the value is no such mapping or list.
        """
        refusal = SETicketGraphInvalidTickets(
            f"Invalid tickets: {value!r}.",  # noqa: E501
            "Must be a non-empty mapping of ticket IDs, as T0.01, to tickets.",
        )
        if isinstance(value, list) and value and all(isinstance(item, (dict, GraphTicket)) for item in value):
            given = [GraphTicket.model_validate(item) for item in value]
            if len({ticket.id for ticket in given}) != len(given):
                raise refusal
            return [*given]
        if (
            not isinstance(value, dict)
            or not value
            or not all(
                isinstance(key, str)
                and re.fullmatch(cls.ID_PATTERN, key, re.ASCII)
                and isinstance(ticket, dict)
                and "id" not in ticket
                for key, ticket in value.items()
            )
        ):
            raise refusal
        return [{**ticket, "id": key} for key, ticket in value.items() if isinstance(ticket, dict)]

    @model_validator(mode="after")
    def validate_references(self) -> TicketGraph:  # noqa: N804
        """Check the sizes and prerequisites of the tickets and the names of the scenarios.

        Returns:
            TicketGraph: The graph.

        Raises:
            SETicketGraphUnknownSize: If a ticket's size has no agent hours.
            SETicketGraphUnknownPrerequisite: If a prerequisite names no ticket of the graph.
            SETicketGraphDuplicateScenario: If two scenarios have one name.
        """
        sizes = {entry.key for entry in self.hours.agent}
        ids = {ticket.id for ticket in self.tickets}
        for ticket in self.tickets:
            ticket_id = ticket.id
            if ticket.size not in sizes:
                raise SETicketGraphUnknownSize(
                    f"Ticket {ticket_id} has the unknown size {ticket.size!r}.",  # noqa: E501
                    "Give it a size of hours.agent.",
                )
            for dep in ticket.deps:
                if dep not in ids:
                    raise SETicketGraphUnknownPrerequisite(
                        f"Ticket {ticket_id} needs {dep}, which is no ticket of the graph.",  # noqa: E501
                        "Correct its deps.",
                    )
        names = [scenario.name for scenario in self.lanes]
        if len(set(names)) != len(names):
            raise SETicketGraphDuplicateScenario(
                f"Two scenarios of lanes share a name: {names}.",  # noqa: E501
                "Give each scenario its own name.",
            )
        return self

    @field_serializer("external_items")
    def serialize_external_items(self, external_items: List[ExternalGroup]) -> Dict[str, List[List[str]]]:
        """Write ``external_items`` back as the mapping of group to items.

        Args:
            external_items (List[ExternalGroup]): The groups.

        Returns:
            Dict[str, List[List[str]]]: The items of each group, in the list's order.
        """
        return {group.key: group.items for group in external_items}

    @field_serializer("tickets")
    def serialize_tickets(
        self, tickets: List[GraphTicket], info: SerializationInfo
    ) -> Dict[str, Dict[str, Union[str, List[str], Dict[str, Union[str, date]], None]]]:
        """Write ``tickets`` back as the mapping of ID to ticket.

        Args:
            tickets (List[GraphTicket]): The tickets.
            info (``SerializationInfo``): Holds the mode and the aliases of the call.

        Returns:
            Dict[str, Dict[str, Union[str, List[str], Dict[str, Union[str, date]], None]]]: Each ticket without its
            ID, in the list's order.
        """
        return {
            ticket.id: ticket.model_dump(mode=info.mode, by_alias=info.by_alias, exclude={"id"}) for ticket in tickets
        }
