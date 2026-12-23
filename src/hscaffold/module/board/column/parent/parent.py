from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, FrozenSet, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState


class ParentColumn:
    """The column of an epic or a phase, worked out from its children (UC-F6-02 step 6).

    Attributes:
        UNDER_WAY (ClassVar[FrozenSet[TicketState]]): The states of a child being worked on.
        logger (Logger): Logger instance.
    """

    UNDER_WAY: ClassVar[FrozenSet[TicketState]] = frozenset(
        {TicketState.PLANNED, TicketState.RUNNING, TicketState.IN_REVIEW}
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the parent column.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def state(self, children: Sequence[TicketState]) -> TicketState:
        """Work out the state of a parent from the states of its children.

        Args:
            children (Sequence[TicketState]): The state of each child.

        Returns:
            TicketState: Done when every child is done, running when work has started, ready when a child can
            start, else backlog.
        """
        done = children.count(TicketState.DONE)
        if not children:
            state = TicketState.BACKLOG
        elif done == len(children):
            state = TicketState.DONE
        elif done or not self.UNDER_WAY.isdisjoint(children):
            state = TicketState.RUNNING
        elif TicketState.READY in children:
            state = TicketState.READY
        else:
            state = TicketState.BACKLOG
        self.logger.debug("A parent of %d children, %d done, is %s.", len(children), done, state.value)
        return state
