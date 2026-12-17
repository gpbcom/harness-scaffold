from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class AgentStats(NamedTuple):
    """What a report says of one agent.

    Attributes:
        model (str): Its model, empty when unknown.
        used (int): Its input and output tokens.
        duration (Optional[float]): The seconds between its first and last own row, ``None`` without rows.
    """

    model: str
    used: int
    duration: Optional[float]
