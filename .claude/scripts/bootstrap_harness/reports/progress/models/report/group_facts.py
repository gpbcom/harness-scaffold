from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Tuple

# First-party imports
from bootstrap_harness.tickets.group.models.group_row import GroupRow


@dataclass(frozen=True)
class GroupFacts:
    """What the progress report knows of a milestone: the tickets of its group and their state (TKT-9, TKT-20).

    Attributes:
        refs (Tuple[str, ...]): The references of the group, as given (``P1``, ``E1.2``, ``T1.40``, ``#12``).
        total (int): Every ticket of the group, done ones included.
        rows (Tuple[GroupRow, ...]): The tickets not done yet, in the order of their prerequisites, with their state.
        startable (Tuple[str, ...]): The approved tickets that may start now.
        ended (bool): Whether every ticket is merged, or nothing moves and nothing may start: the group waits for the
            person.
        off_board (Tuple[str, ...]): The tickets of the roadmap's phases named by the group that the board does not
            hold under them, so not counted in ``total``.
    """

    refs: Tuple[str, ...]
    total: int
    rows: Tuple[GroupRow, ...]
    startable: Tuple[str, ...]
    ended: bool
    off_board: Tuple[str, ...] = ()

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def done(self) -> int:
        """Return how many tickets of the group are done: merged, or closed on GitHub.

        Returns:
            int: The tickets of the group left out of the rows, and those the rows show merged.
        """
        return self.total - len(self.rows) + sum(1 for row in self.rows if row.state == "merged")
