from __future__ import annotations

# Standard library imports
from dataclasses import dataclass


@dataclass(frozen=True)
class ThrottleConfig:
    """The settings of the API throttle shared by every session of the machine (TKT-35, D41).

    Attributes:
        max_running (int): The most agents that run at once, across every session; 0 sets no cap.
        max_starts_per_minute (int): The most agents that start within ``start_window_s``; 0 sets no cap.
        start_window_s (float): The window of the starts cap: a minute, shorter only in tests.
        backoff_first_s (float): The hold after a rate-limit answer that gives no delay, the first time.
        backoff_max_s (float): The longest hold of the back-off, which doubles from ``backoff_first_s``.
        wait_limit_s (float): How long an agent waits for the throttle before it starts anyway, below the timeout of
            the SubagentStart hook.
        max_hold_s (float): How long a running agent's slot is held at most, when no hook releases it.
        poll_s (float): How long a waiting process sleeps between two tries.
    """

    max_running: int
    max_starts_per_minute: int
    start_window_s: float
    backoff_first_s: float
    backoff_max_s: float
    wait_limit_s: float
    max_hold_s: float
    poll_s: float
