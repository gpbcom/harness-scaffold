from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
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
        external_items (Dict[str, List[List[str]]]): The external items of each group.
        tickets (Dict[str, GraphTicket]): The tickets by ID, in the graph's order.

    Notes:
        The keys are read as the roadmap writes them, and a scenario as the triple ``[name, lanes, review_factor]``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    about: Optional[str] = Field(default=None, description="What the graph is.")
    hours: GraphHours = Field(description="The hours of each size.")
    lanes: List[GraphScenario] = Field(description="The scenarios of the schedule.")
    external_items: Dict[str, List[List[str]]] = Field(default={}, description="The external items of each group.")
    tickets: Dict[str, GraphTicket] = Field(description="The tickets by ID, in the graph's order.")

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
    def validate_external_items(cls, value: JsonValue) -> Dict[str, List[List[str]]]:
        """Check that ``external_items`` maps groups to lists of lists of strings, or default it.

        Args:
            value (JsonValue): The raw mapping.

        Returns:
            Dict[str, List[List[str]]]: The stripped mapping, empty for ``None``.

        Raises:
            SETicketGraphInvalidExternalItems: If the value has another shape or holds an empty string.
        """
        if value is None:
            return {}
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
            raise SETicketGraphInvalidExternalItems(
                f"Invalid external_items: {value!r}.",  # noqa: E501
                "Must be a mapping of groups to lists of lists of non-empty strings.",
            )
        return items

    @field_validator("tickets", mode="before")
    def validate_tickets(
        cls, value: Union[JsonValue, Dict[str, GraphTicket]]
    ) -> Union[JsonValue, Dict[str, GraphTicket]]:
        """Check that ``tickets`` is a non-empty mapping of ticket IDs to tickets.

        Args:
            value (Union[JsonValue, Dict[str, GraphTicket]]): The raw mapping.

        Returns:
            Union[JsonValue, Dict[str, GraphTicket]]: The mapping, in its order, which Pydantic then validates.

        Raises:
            SETicketGraphInvalidTickets: If the value is no such mapping.
        """
        if (
            not isinstance(value, dict)
            or not value
            or not all(
                isinstance(key, str)
                and re.fullmatch(cls.ID_PATTERN, key, re.ASCII)
                and isinstance(ticket, (dict, GraphTicket))
                for key, ticket in value.items()
            )
        ):
            raise SETicketGraphInvalidTickets(
                f"Invalid tickets: {value!r}.",  # noqa: E501
                "Must be a non-empty mapping of ticket IDs, as T0.01, to tickets.",
            )
        return value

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
        for ticket_id, ticket in self.tickets.items():
            if ticket.size not in self.hours.agent:
                raise SETicketGraphUnknownSize(
                    f"Ticket {ticket_id} has the unknown size {ticket.size!r}.",  # noqa: E501
                    "Give it a size of hours.agent.",
                )
            for dep in ticket.deps:
                if dep not in self.tickets:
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
