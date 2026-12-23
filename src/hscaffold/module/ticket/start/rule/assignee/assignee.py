from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence


class StartAssignee:
    """The assignee condition of the start rule (BR-F5-08, BR-F5-11).

    Attributes:
        REASON (ClassVar[str]): The reason of a ticket the person starting is not the verified assignee of.
        own (List[str]): The tickets the verified person starting holds, in the order given.
        active (bool): Whether the condition applies, ``False`` when the project has no team section.
        logger (Logger): The logger of the class.

    Notes:
        - It calls no adapter: the claim is made before the tickets are judged, and gives it ``own``.
    """

    REASON: ClassVar[str] = "{ticket} has no verified assignee who is the person starting it."

    def __init__(self, own: Sequence[str], active: bool = True, logger: Optional[Logger] = None) -> None:
        """Create the condition.

        Args:
            own (Sequence[str]): The tickets the verified person starting holds.
            active (bool): Whether the condition applies.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.own: List[str] = list(own)
        self.active = active
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def reason(self, ticket_id: str) -> Optional[str]:
        """Give the reason the assignee condition holds one ticket.

        Args:
            ticket_id (str): The ticket judged.

        Returns:
            Optional[str]: The reason, ``None`` when the condition is not active or the ticket is in ``own``.
        """
        if not self.active:
            self.logger.debug("The assignee condition is not active, %s is not held.", ticket_id)
            return None
        if ticket_id in self.own:
            self.logger.debug("The person starting holds %s.", ticket_id)
            return None
        self.logger.debug("The person starting does not hold %s.", ticket_id)
        return self.REASON.format(ticket=ticket_id)

    def is_reason(self, reason: str) -> bool:
        """Tell whether a reason of the start rule is the one of this condition.

        Args:
            reason (str): The reason to judge.

        Returns:
            bool: Whether it is ``REASON`` formatted with some ticket.
        """
        return reason == self.REASON.format(ticket=reason.partition(" ")[0])
