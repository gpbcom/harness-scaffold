from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple, Optional

# First-party imports
from bootstrap_harness.reports.gantt.models.field_wait import FieldWait


class TicketNode(NamedTuple):
    """One ticket of ``ticket-graph.json``.

    Attributes:
        size (str): Its size, ``S``, ``M`` or ``L``.
        deps (List[str]): The tickets whose merged output it needs.
        external (List[str]): The external items its acceptance needs.
        area (str): The areas it changes, as the graph writes them.
        field (Optional[FieldWait]): Set when the ticket only exists once an external item has happened.
    """

    size: str
    deps: List[str]
    external: List[str]
    area: str
    field: Optional[FieldWait]
