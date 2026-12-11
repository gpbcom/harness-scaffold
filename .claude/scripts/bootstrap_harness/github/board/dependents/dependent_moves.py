from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple, cast

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class DependentMoves:
    """The card moves a move to done brings: the tickets it unblocks, and their epics and phases.

    Attributes:
        TRIGGER (ClassVar[str]): The only column whose move brings extra moves.
        MOVABLE (ClassVar[str]): The only cached column an extra ticket move starts from.
        TARGET (ClassVar[str]): The only column an extra ticket move goes to.
        graph (JsonTypes.Object): The ticket graph, whose ``tickets`` hold each ticket's ``deps``.
        tickets (List[Dict[str, str]]): The roadmap tickets in roadmap order, with their ``id``, ``epic`` and ``phase``.
        logger (Logger): Logger instance.

    Notes:
        - It is pure logic: no call to GitHub, git or the disk (BR-F6-07, UC-F6-02).
        - It only picks cards the full sync would move anyway (D47): **a card cached in any column but backlog is a
          person's hand move and is left as it is**.
    """

    TRIGGER: ClassVar[str] = "done"
    MOVABLE: ClassVar[str] = "backlog"
    TARGET: ClassVar[str] = "ready"

    def __init__(self, graph: JsonTypes.Object, tickets: List[Dict[str, str]], logger: Optional[Logger] = None) -> None:
        """Keep the graph and the roadmap tickets.

        Args:
            graph (JsonTypes.Object): The ticket graph.
            tickets (List[Dict[str, str]]): The roadmap tickets in roadmap order.
            logger (Optional[Logger]): Logger instance.
        """
        self.graph = graph
        self.tickets = tickets
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def dependents(self, ticket: str) -> List[str]:
        """List the tickets that wait on a ticket.

        Args:
            ticket (str): The ticket ID.

        Returns:
            List[str]: The IDs of the tickets whose ``deps`` include the ticket, in roadmap order.
        """
        nodes = cast(Dict[str, Dict[str, List[str]]], self.graph.get("tickets", {}))
        found = [row["id"] for row in self.tickets if ticket in nodes.get(row["id"], {}).get("deps", [])]
        self.logger.debug("%d tickets wait on %s.", len(found), ticket)
        return found

    def moves(
        self, ticket: str, status: str, statuses: Dict[str, str], columns: Dict[str, str]
    ) -> List[Tuple[str, str]]:
        """Work out the extra card moves of a move.

        Args:
            ticket (str): The ticket moved.
            status (str): The column it moves to.
            statuses (Dict[str, str]): The column each card should be in, with the ticket counted done.
            columns (Dict[str, str]): The column the local cache holds for each card.

        Returns:
            List[Tuple[str, str]]: The ``(card, column)`` moves: the unblocked tickets, then their epics and phases.
        """
        if status != self.TRIGGER:
            return []
        rows = {row["id"]: row for row in self.tickets}
        own = rows.get(ticket, {})
        moved: List[str] = []
        for dependent in self.dependents(ticket):
            if statuses.get(dependent) == self.TARGET and columns.get(dependent) == self.MOVABLE:
                moved.append(dependent)
            else:
                self.logger.debug("Left %s as it is.", dependent)
        result: List[Tuple[str, str]] = [(ident, self.TARGET) for ident in moved]
        skipped = {own.get("epic", ""), own.get("phase", "")}
        parents: List[str] = []
        for kind in ("epic", "phase"):
            for ident in moved:
                parent = rows[ident].get(kind, "")
                if parent and parent not in skipped and parent not in parents:
                    parents.append(parent)
        for parent in parents:
            if parent in statuses and columns.get(parent) != statuses[parent]:
                result.append((parent, statuses[parent]))
        self.logger.debug("The move of %s to %s brings %d moves.", ticket, status, len(result))
        return result
