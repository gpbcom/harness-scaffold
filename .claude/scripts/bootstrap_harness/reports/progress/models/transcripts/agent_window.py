from __future__ import annotations

# Standard library imports
from typing import Dict, NamedTuple, Optional


class AgentWindow(NamedTuple):
    """The time and the tokens of one step of a workflow.

    Attributes:
        first (Optional[float]): The moment of its first row.
        last (Optional[float]): The moment of its last row.
        used (Dict[str, int]): Its tokens by short kind name (``in``, ``out``, ``cache_write``, ``cache_read``).
        model (str): Its model, empty when unknown.
        first_context (int): The context of its first API call: input, cache write and cache read tokens.
    """

    first: Optional[float]
    last: Optional[float]
    used: Dict[str, int]
    model: str
    first_context: int
