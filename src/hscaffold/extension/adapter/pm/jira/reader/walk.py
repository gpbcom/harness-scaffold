from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import TicketState


class TransitionWalk:
    """Chooses the next Jira workflow transition of a move, with no network call.

    Attributes:
        logger (Logger): Logger of the walk.

    Notes:
        - A transition is a tuple of its id, its name and the name of the status it leads to.
        - It lets the adapter walk the permitted transitions of a workflow that has no direct one.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the walk.

        Args:
            logger (Optional[Logger]): Logger of the walk.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, answer: JsonValue) -> List[Tuple[str, str, str]]:
        """Read the transitions Jira offers.

        Args:
            answer (JsonValue): The answer of ``GET /rest/api/3/issue/<key>/transitions``.

        Returns:
            List[Tuple[str, str, str]]: The id, name and target status of each well-formed entry, in order.
        """
        transitions: List[Tuple[str, str, str]] = []
        entries = answer.get("transitions") if isinstance(answer, dict) else None
        if not isinstance(entries, list):
            self.logger.debug("The answer holds no list of transitions.")
            return transitions
        for entry in entries:
            if not isinstance(entry, dict):
                self.logger.debug("Skipped a transition that is not an object.")
                continue
            identifier = entry.get("id")
            name = entry.get("name")
            target = entry.get("to")
            status = target.get("name") if isinstance(target, dict) else None
            if isinstance(identifier, str) and isinstance(name, str) and isinstance(status, str):
                transitions.append((identifier, name, status))
            else:
                self.logger.debug("Skipped a malformed transition.")
        self.logger.debug("Read %d transitions.", len(transitions))
        return transitions

    def waypoints(self, mapping: ColumnMapping, current: Optional[TicketState], target: TicketState) -> List[str]:
        """List the columns strictly between the current state and the target, nearest to the target first.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.
            current (Optional[TicketState]): The current state, or ``None`` when it is unknown.
            target (TicketState): The state to reach.

        Returns:
            List[str]: The columns, without the target's column and without duplicates.
        """
        states = mapping.STATES
        goal = states.index(target)
        if current is None:
            indexes = range(goal - 1, -1, -1)
        elif states.index(current) < goal:
            indexes = range(goal - 1, states.index(current), -1)
        else:
            indexes = range(goal + 1, states.index(current))
        target_column = mapping.column_for(target).casefold()
        columns: List[str] = []
        for index in indexes:
            column = mapping.column_for(states[index])
            if column.casefold() != target_column and column not in columns:
                columns.append(column)
        self.logger.debug("Waypoints to %s: %s.", target.value, columns)
        return columns

    def choose(
        self,
        available: List[Tuple[str, str, str]],
        target: str,
        waypoints: List[str],
        visited: List[str],
    ) -> Optional[Tuple[str, str, str]]:
        """Choose the next transition of a move.

        Args:
            available (List[Tuple[str, str, str]]): The transitions Jira offers.
            target (str): The status to reach.
            waypoints (List[str]): The intermediate statuses, nearest to the target first.
            visited (List[str]): The statuses already walked through.

        Returns:
            Optional[Tuple[str, str, str]]: The chosen transition, or ``None`` when none fits.
        """
        wanted = target.casefold()
        for transition in available:
            if transition[2].casefold() == wanted:
                self.logger.debug("Chose the direct transition %s.", transition[0])
                return transition
        seen = {status.casefold() for status in visited}
        for waypoint in waypoints:
            key = waypoint.casefold()
            if key in seen:
                continue
            for transition in available:
                if transition[2].casefold() == key:
                    self.logger.debug("Chose transition %s through %s.", transition[0], waypoint)
                    return transition
        self.logger.debug("No transition leads towards %s.", target)
        return None
