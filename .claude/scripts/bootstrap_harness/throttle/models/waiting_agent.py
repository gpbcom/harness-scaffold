from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class WaitingAgent(NamedTuple):
    """An agent whose SubagentStart hook waits for the API throttle, as its waiting file says.

    Attributes:
        pid (int): The process of the hook that waits.
        agent (str): The agent, as ``<agent type> <agent id>``.
        since (float): When it began to wait, in seconds since the epoch.
        reason (str): Why it waits, such as ``10 of 10 agents running``.
    """

    pid: int
    agent: str
    since: float
    reason: str
