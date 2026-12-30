from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow


class TicketStartChoice:
    """The choice of the tickets of a group that start together (BR-F5-17).

    Attributes:
        logger (Logger): The logger of the class.

    Notes:
        - The choice is a maximum independent set of the conflict graph, found by an exact branch and bound over
          bitmasks: a group holds a few dozen tickets at most, and a branch is cut as soon as it cannot beat the best
          set found.
        - **Of two sets of the same size, the one that comes first in the given order wins**: the search takes each
          ticket before it leaves it out, so the first largest set it finds is the earliest. A caller orders the
          tickets with ``order`` first, so that the one with the most work after it goes first.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the choice.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _work_after(self, ticket: str, dependents: Dict[str, List[str]]) -> int:
        """Count the tickets that need a ticket, directly or through others.

        Args:
            ticket (str): The ticket.
            dependents (Dict[str, List[str]]): For each ticket, those that name it as a prerequisite.

        Returns:
            int: The number of distinct tickets that need it, itself left out, a cycle included.

        Notes:
            - Runs for every event: its outcome is logged by ``order``.
        """
        seen: Set[str] = {ticket}
        waiting = [ticket]
        while waiting:
            for dependent in dependents.get(waiting.pop(), []):
                if dependent not in seen:
                    seen.add(dependent)
                    waiting.append(dependent)
        return len(seen) - 1

    def _search(self, neighbours: List[int], chosen: int, free: int, best: int) -> int:
        """Find the largest set of free tickets that extends a chosen one, or keep the best set when none beats it.

        Args:
            neighbours (List[int]): For each ticket, by its position, the bitmask of those it conflicts with.
            chosen (int): The bitmask of the tickets chosen on this branch.
            free (int): The bitmask of the tickets still free to add: no chosen one conflicts with them.
            best (int): The bitmask of the best set found so far.

        Returns:
            int: The bitmask of the best set, the earliest in the given order among the largest.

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

    def order(self, tickets: Sequence[str], rows: Sequence[RoadmapTicketRow]) -> List[str]:
        """Order tickets by the work after them in the ticket graph, the most first.

        Args:
            tickets (Sequence[str]): The ids of the tickets.
            rows (Sequence[RoadmapTicketRow]): The rows of the roadmap, whose prerequisites make the graph.

        Returns:
            List[str]: The tickets, most work after them first, ties in the given order.

        Notes:
            - An id with no row counts no work after it.
        """
        known = {row.id for row in rows}
        dependents: Dict[str, List[str]] = {}
        for row in rows:
            for needed in row.prerequisites:
                dependents.setdefault(needed, []).append(row.id)
        missing = [ticket for ticket in tickets if ticket not in known]
        if missing:
            self.logger.warning("No roadmap row for %s, counted with no work after.", ", ".join(missing))
        work = {ticket: self._work_after(ticket, dependents) if ticket in known else 0 for ticket in tickets}
        ordered = sorted(tickets, key=work.__getitem__, reverse=True)
        self.logger.debug("Ordered %d tickets by the work after them.", len(ordered))
        return ordered

    def largest(
        self, tickets: Sequence[str], conflicts: Sequence[Tuple[str, str]], cap: Optional[int] = None
    ) -> List[str]:
        """Choose the largest set of tickets no two of which conflict, then keep at most the cap of them.

        Args:
            tickets (Sequence[str]): The ids of the candidates, in the order of preference.
            conflicts (Sequence[Tuple[str, str]]): The pairs that cannot run together, each holding both ways.
            cap (Optional[int]): The most tickets to keep, no limit when ``None``.

        Returns:
            List[str]: The first tickets, up to the cap, of the earliest largest set, in the given order.

        Notes:
            - A pair naming an id that is not a candidate is ignored.
        """
        position = {ticket: index for index, ticket in enumerate(tickets)}
        neighbours = [0] * len(tickets)
        for one, other in conflicts:
            if one in position and other in position and one != other:
                neighbours[position[one]] |= 1 << position[other]
                neighbours[position[other]] |= 1 << position[one]
        best = self._search(neighbours, 0, (1 << len(tickets)) - 1, 0)
        chosen = [ticket for index, ticket in enumerate(tickets) if best >> index & 1]
        if cap is not None and len(chosen) > max(cap, 0):
            self.logger.debug("The cap of %d leaves out %d tickets of the set.", cap, len(chosen) - max(cap, 0))
            chosen = chosen[: max(cap, 0)]
        self.logger.info("Chose %d of %d tickets to run together.", len(chosen), len(tickets))
        return chosen
