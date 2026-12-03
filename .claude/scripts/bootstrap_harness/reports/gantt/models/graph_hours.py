from __future__ import annotations

# Standard library imports
from typing import Dict, NamedTuple


class GraphHours(NamedTuple):
    """The hours per size of ``ticket-graph.json``.

    Attributes:
        agent (Dict[str, float]): The agent hours of each size.
        human (Dict[str, float]): The review hours of each size.
        per_day (float): The working hours of one day.
    """

    agent: Dict[str, float]
    human: Dict[str, float]
    per_day: float
