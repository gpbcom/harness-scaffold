from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.engine.orchestrator.notify.exception import SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class FailingSink(NotifySink):
    """A sink that fails every delivery, and records what it was asked to deliver."""

    def __init__(self, config: NotifySinkConfig) -> None:
        super().__init__(config)
        self.attempted: List[Notification] = []

    async def deliver(self, notification: Notification) -> None:
        self.attempted.append(notification)
        raise SENotifySinkFailedError("The sink is a failing one.", "Use another sink.")
