from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class RunAgent:
    """One agent of a live run, as the progress report shows it (TKT-9).

    Attributes:
        state (str): ``✅`` returned, ``🔄`` working, ``⛔`` blocked by another task's file (TKT-19), ``❌`` lost when
            its run ended without it.
        label (str): The label the workflow gave it.
        phase (str): The phase it works in.
        model (str): Its model with its icon, such as ``🔵 sonnet``.
        duration_s (Optional[float]): The seconds between its first and last row, ``None`` without rows.
        tokens (int): Its input and output tokens.
        result (str): Its result in one line, the reasons it is blocked first, empty while it works.
    """

    state: str
    label: str
    phase: str
    model: str
    duration_s: Optional[float]
    tokens: int
    result: str
