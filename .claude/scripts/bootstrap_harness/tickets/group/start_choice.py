from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Set


class StartChoice:
    """The tickets of a group that start together: the largest set of them that changes nothing in common (TKT-16).

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - The candidates are the approved tickets the start rule lets start one by one; two of them conflict when they
          change one area or one file of their plans (``StartRule.overlap``). The choice is a maximum independent set
          of that conflict graph, found by an exact branch and bound over bitmasks: a group holds a few dozen tickets
          at most, and a branch is cut as soon as it cannot beat the best set found.
        - **Of two sets of the same size, the one that comes first in roadmap order wins**: the search takes each
          ticket before it leaves it out, in the order of the group, so the first largest set it finds is the earliest.
        - ``next`` once took the tickets greedily in roadmap order: T3.09, which overlapped seven waiting tickets,
          held them all back, and two tickets started where four could (L-115).
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the choice.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _search(self, neighbours: List[int], chosen: int, free: int, best: int) -> int:
        """Return the largest set of free tickets that extends a chosen one, or the best set when none beats it.

        Args:
            neighbours (List[int]): For each ticket, by its position in the group, the bitmask of those it conflicts
                with.
            chosen (int): The bitmask of the tickets chosen on this branch.
            free (int): The bitmask of the tickets still free to add: no chosen one conflicts with them.
            best (int): The bitmask of the best set found so far.

        Returns:
            int: The bitmask of the best set, the earliest in the order of the group among the largest.

        Notes:
            - Runs for every event: its outcome is logged by ``largest``.
        """
        if chosen.bit_count() + free.bit_count() <= best.bit_count():
            return best
        if not free:
            return chosen
        first = free & -free
        taken = free & ~first & ~neighbours[first.bit_length() - 1]
        best = self._search(neighbours, chosen | first, taken, best)
        return self._search(neighbours, chosen, free & ~first, best)

    ############################
    # Publicly Exposed Methods #
    ############################

    def largest(self, tickets: List[str], conflicts: Dict[str, Set[str]]) -> List[str]:
        """Return the largest set of tickets no two of which conflict, the earliest in their order among the largest.

        Args:
            tickets (List[str]): The candidates, in roadmap order.
            conflicts (Dict[str, Set[str]]): For each ticket, those it conflicts with; a missing ticket conflicts with
                none, and a conflict named on one side holds both ways.

        Returns:
            List[str]: The chosen tickets, in roadmap order.
        """
        position = {ticket: index for index, ticket in enumerate(tickets)}
        neighbours = [0] * len(tickets)
        for ticket, others in conflicts.items():
            for other in others:
                if ticket in position and other in position and other != ticket:
                    neighbours[position[ticket]] |= 1 << position[other]
                    neighbours[position[other]] |= 1 << position[ticket]
        best = self._search(neighbours, 0, (1 << len(tickets)) - 1, 0)
        chosen = [ticket for index, ticket in enumerate(tickets) if best >> index & 1]
        self.logger.debug("Chose %d of %d tickets that change nothing in common.", len(chosen), len(tickets))
        return chosen
