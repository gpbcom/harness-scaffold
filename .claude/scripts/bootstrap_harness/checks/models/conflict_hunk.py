from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Tuple


class ConflictHunk(NamedTuple):
    """One place where a ticket's version of a file and ``origin/develop``'s do not merge (TKT-6).

    Attributes:
        line (int): The line of the 3-way merge where the conflict opens, counted from 1.
        ticket (Tuple[str, ...]): The ticket's lines there.
        base (Tuple[str, ...]): The lines of the merge base there.
        develop (Tuple[str, ...]): The lines of ``origin/develop`` there.
    """

    line: int
    ticket: Tuple[str, ...]
    base: Tuple[str, ...]
    develop: Tuple[str, ...]
