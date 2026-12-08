from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class ThrottleState:
    """What the API throttle remembers between two hooks: the recent starts and the hold after a rate-limit answer.

    Attributes:
        starts (Tuple[float, ...]): When the agents of the start window started, in seconds since the epoch.
        cooldown_until (float): Until when no agent starts, in seconds since the epoch; 0 for no hold.
        backoff_s (float): The last back-off applied, which the next rate-limit answer without a delay doubles.
        signal_at (float): When the last rate-limit answer was recorded; 0 for none.
        signal_error (str): What the last answer was: ``rate_limit``, ``overloaded`` or ``manual``.
        signal_agent (str): The agent that met it, as ``<agent type> <agent id>``, empty when unknown.
        signal_delay_s (float): The hold the last answer set, in seconds.
    """

    starts: Tuple[float, ...] = ()
    cooldown_until: float = 0.0
    backoff_s: float = 0.0
    signal_at: float = 0.0
    signal_error: str = ""
    signal_agent: str = ""
    signal_delay_s: float = 0.0
