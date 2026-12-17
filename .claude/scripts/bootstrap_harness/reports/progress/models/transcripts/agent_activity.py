from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class AgentActivity(NamedTuple):
    """What an agent's transcript and meta file tell of its activity.

    Attributes:
        agent_type (str): The ``agentType`` of its meta file, empty when the file or the key is missing.
        first_row_at (Optional[float]): The moment of its earliest own timestamped row, never one copied from the
            conversation, ``None`` without one.
        last_row_at (Optional[float]): The moment of its latest own timestamped row, ``None`` without one.
        turns (int): Its API calls, each message id counted once.
        pending_tool (str): The name of its last tool call that no later result answers, empty when none.
        pending_since (Optional[float]): The moment of the row holding that tool call, ``None`` when none.
        pending_timeout_s (Optional[float]): That tool call's timeout in seconds, ``None`` when unknown.
    """

    agent_type: str
    first_row_at: Optional[float]
    last_row_at: Optional[float]
    turns: int
    pending_tool: str
    pending_since: Optional[float]
    pending_timeout_s: Optional[float]
