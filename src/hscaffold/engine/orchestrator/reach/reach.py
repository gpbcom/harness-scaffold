from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability


class TicketReachBuilder:
    """Builds the way a person reaches a ticket when the AI tool keeps no conversation for it.

    Attributes:
        logger (Logger): Logger of the builder.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(
        self,
        ticket: str,
        skill: str,
        profile: Optional[DesktopProfile] = None,
        pull_request: Optional[int] = None,
        address: Optional[str] = None,
    ) -> Optional[TicketReach]:
        """Build the reach of one ticket.

        Args:
            ticket (str): The ticket's ID.
            skill (str): The name of the command skill to call with the ID.
            profile (Optional[DesktopProfile]): The desktop side of the AI tool, ``None`` when it has none.
            pull_request (Optional[int]): The number of the pull request.
            address (Optional[str]): The pull request's address.

        Returns:
            Optional[TicketReach]: The reach, or ``None`` when the tool keeps a conversation per ticket.
        """
        if profile and AdapterCapability.CONVERSATION in profile.has():
            self.logger.debug("No reach for %s: the tool keeps a conversation for it.", ticket)
            return None
        hint = None
        if profile and profile.pull_request_hint and pull_request is not None:
            hint = profile.pull_request_hint.replace("{number}", str(pull_request))
        self.logger.debug("Built the reach of %s with the skill %s.", ticket, skill)
        return TicketReach(ticket=ticket, address=address, skill=skill, hint=hint)
