from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class RunningAgent(NamedTuple):
    """An agent that holds a running slot of the API throttle, as its slot file says.

    Attributes:
        pid (int): The holder process that keeps the slot for the agent.
        agent (str): The agent, as ``<agent type> <agent id>``.
        since (float): When it took the slot, in seconds since the epoch.
        slot (str): The name of the slot file.
    """

    pid: int
    agent: str
    since: float
    slot: str
