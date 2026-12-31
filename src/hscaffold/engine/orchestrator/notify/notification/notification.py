from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from functools import partial
from hashlib import sha256
from logging import Logger, getLogger
from typing import Callable, ClassVar, Dict, Optional

# First-party imports
from hscaffold.engine.orchestrator.reach.reach import TicketReachBuilder
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile


class NotificationBuilder:
    """Builds the notification of one moment, from words the engine wrote and no text of anyone else.

    Attributes:
        SUMMARIES (ClassVar[Dict[NotifyEvent, str]]): The sentence of each event, with ``{ticket}`` and ``{tool}``.
        SKILLS (ClassVar[Dict[NotifyEvent, str]]): The command skill that answers each event, if one does.
        NO_TICKET (ClassVar[str]): What fills ``{ticket}`` when there is no ticket.
        NO_TOOL (ClassVar[str]): What fills ``{tool}`` when no tool is named.
        ID_LENGTH (ClassVar[int]): The number of characters of an id.
        clock (Callable[[], datetime]): Gives the current time, with its time zone.
        logger (Logger): Logger of the builder.
    """

    SUMMARIES: ClassVar[Dict[NotifyEvent, str]] = {
        NotifyEvent.CHECKS_FAILED: "The checks of {ticket} failed.",
        NotifyEvent.CODE_TO_REVIEW: "The code of {ticket} waits for your review.",
        NotifyEvent.COMMENTS_REPORTED: "Review comments on {ticket} were reported.",
        NotifyEvent.FIX_PLAN_TO_APPROVE: "The plan of a fix of {ticket} waits for your approval.",
        NotifyEvent.FIX_PUSHED: "A fix of {ticket} was pushed.",
        NotifyEvent.FIX_TO_REVIEW: "A fix of {ticket} waits for your review.",
        NotifyEvent.PLAN_TO_APPROVE: "The plan of {ticket} waits for your approval.",
        NotifyEvent.RUN_CAPPED: "The run of {ticket} reached its cap.",
        NotifyEvent.RUN_DEADLOCKED: "The run of {ticket} can no longer progress.",
        NotifyEvent.RUN_FAILED: "The run of {ticket} failed.",
        NotifyEvent.RUN_STOPPED: "The run of {ticket} stopped.",
        NotifyEvent.TOOL_NEEDS_INPUT: "Your input is needed by {tool}.",
    }
    SKILLS: ClassVar[Dict[NotifyEvent, str]] = {
        NotifyEvent.CHECKS_FAILED: "tickets-run",
        NotifyEvent.CODE_TO_REVIEW: "tickets-approve",
        NotifyEvent.COMMENTS_REPORTED: "tickets-run",
        NotifyEvent.FIX_PLAN_TO_APPROVE: "tickets-approve",
        NotifyEvent.FIX_PUSHED: "tickets-run",
        NotifyEvent.FIX_TO_REVIEW: "tickets-approve",
        NotifyEvent.PLAN_TO_APPROVE: "tickets-approve",
        NotifyEvent.RUN_CAPPED: "tickets-run",
        NotifyEvent.RUN_DEADLOCKED: "tickets-run",
        NotifyEvent.RUN_FAILED: "tickets-run",
        NotifyEvent.RUN_STOPPED: "tickets-run",
    }
    NO_TICKET: ClassVar[str] = "the project"
    NO_TOOL: ClassVar[str] = "the AI coding tool"
    ID_LENGTH: ClassVar[int] = 16

    def __init__(self, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            clock (Optional[Callable[[], datetime]]): Gives the current time, the current UTC time when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.clock = clock if clock else partial(datetime.now, UTC)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(
        self,
        event: NotifyEvent,
        project: str,
        ticket: Optional[str] = None,
        pull_request: Optional[int] = None,
        address: Optional[str] = None,
        profile: Optional[DesktopProfile] = None,
        moment: str = "",
        tool: str = "",
    ) -> Notification:
        """Build the notification of one moment.

        Args:
            event (NotifyEvent): The moment that needs the person.
            project (str): The project.
            ticket (Optional[str]): The ticket's ID.
            pull_request (Optional[int]): The number of the pull request.
            address (Optional[str]): The address to open.
            profile (Optional[DesktopProfile]): The desktop side of the AI tool.
            moment (str): What tells this moment from another of the same event, only used in the id.
            tool (str): The name of the AI coding tool.

        Returns:
            Notification: The notification.

        Notes:
            - The same event, project, ticket, pull request and moment give the same id.
        """
        key = f"{event.value}|{project}|{ticket or ''}|{pull_request or ''}|{moment}"
        identifier = sha256(key.encode("utf-8")).hexdigest()[: self.ID_LENGTH]
        skill = self.SKILLS.get(event)
        reach = TicketReachBuilder().build(ticket, skill, profile, pull_request, address) if ticket and skill else None
        summary = self.SUMMARIES[event].replace("{ticket}", ticket or self.NO_TICKET)
        self.logger.debug("Built the notification %s of the event %s.", identifier, event.value)
        return Notification(
            id=identifier,
            event=event,
            project=project,
            ticket=ticket,
            pull_request=pull_request,
            address=address,
            skill=reach.skill if reach else None,
            hint=reach.hint if reach else None,
            summary=summary.replace("{tool}", tool or self.NO_TOOL),
            time=self.clock(),
        )
