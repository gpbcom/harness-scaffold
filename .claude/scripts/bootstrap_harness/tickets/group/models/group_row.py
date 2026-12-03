from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class GroupRow:
    """The state of one ticket of a group, as ``tickets.py resolve --json`` prints it (TKT-20).

    Attributes:
        ticket (str): The ticket ID.
        state (str): Its state: ``merged``, ``review``, ``code_review``, ``running``, ``approved``, ``planned``,
            ``planning`` or ``no_plan``.
        title (str): Its title.
        waits_for (List[str]): The prerequisites that are not done yet.
        can_start (bool): Whether it may start now.
        problems (List[str]): Why it may not start, for an approved ticket.

    Notes:
        The fields are in the order of the JSON keys the command prints, which ``dataclasses.asdict`` keeps.
    """

    ticket: str
    state: str
    title: str
    waits_for: List[str]
    can_start: bool
    problems: List[str]
