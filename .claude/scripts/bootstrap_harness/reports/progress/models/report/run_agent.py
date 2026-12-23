from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class RunAgent:
    """One agent of a live run, as the progress report shows it (TKT-9).

    Attributes:
        state (str): ``✅`` returned, ``🔄`` working, ``⛔`` blocked by another task's file (TKT-19), ``❌`` failed or
            lost when its run ended without it, ``⏹️`` stopped by hand, ``🧢`` capped at its turn limit, ``🔇`` silent.
        label (str): The label the workflow gave it.
        phase (str): The phase it works in.
        model (str): Its model with its icon, such as ``🔵 sonnet``.
        duration_s (Optional[float]): The seconds between its first and last row, ``None`` without rows.
        tokens (int): Its input and output tokens.
        result (str): Its result in one line, the reasons it is blocked first, empty while it works.
        task (str): The task of its label (``K01``, ``K100``), empty when the label names none.
        blocked_files (Tuple[str, ...]): The files its result says block it, empty when none.
        turns (int): Its API calls so far.
        turn_limit (Optional[int]): Its agent type's turn limit, ``None`` when unknown.
    """

    state: str
    label: str
    phase: str
    model: str
    duration_s: Optional[float]
    tokens: int
    result: str
    task: str = ""
    blocked_files: Tuple[str, ...] = ()
    turns: int = 0
    turn_limit: Optional[int] = None
