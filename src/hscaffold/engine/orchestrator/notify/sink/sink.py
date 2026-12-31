from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class NotifySink(ABC):
    """One way of telling the person, as one sink of ``orchestrator.notify`` sets it.

    Attributes:
        config (NotifySinkConfig): The settings of the sink.
        logger (Logger): Logger of the sink.
    """

    def __init__(self, config: NotifySinkConfig, logger: Optional[Logger] = None) -> None:
        """Create the sink.

        Args:
            config (NotifySinkConfig): The settings of the sink.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.config = config
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def accepts(self, event: NotifyEvent) -> bool:
        """Tell whether the sink is told one event.

        Args:
            event (NotifyEvent): The event.

        Returns:
            bool: Whether the config of the sink accepts the event.
        """
        return self.config.accepts(event)

    @abstractmethod
    async def deliver(self, notification: Notification) -> None:
        """Tell the person one notification.

        Args:
            notification (Notification): What to tell.

        Raises:
            SENotifySinkFailedError: If the notification cannot be delivered.
        """
