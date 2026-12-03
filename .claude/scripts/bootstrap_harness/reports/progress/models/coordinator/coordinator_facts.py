from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class CoordinatorFacts:
    """The work of the main session and of its helper agents between two moments.

    Attributes:
        since (float): The start of the window.
        until (float): The end of the window.
        sessions (int): The main sessions that worked in it.
        agents (int): The helper agents that worked in it.
        active_s (Dict[str, float]): The active seconds by kind of branch.
        tokens (Dict[str, Dict[str, int]]): The tokens by kind of branch, then by short kind name.
        branch_active_s (Dict[str, float]): The active seconds by branch, in order of first work.
        branch_tokens (Dict[str, int]): The tokens by branch, in the same order.
    """

    since: float
    until: float
    sessions: int
    agents: int
    active_s: Dict[str, float]
    tokens: Dict[str, Dict[str, int]]
    branch_active_s: Dict[str, float]
    branch_tokens: Dict[str, int]
