from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class RecordingSink(NotifySink):
    """A sink that records each notification delivered to it."""

    def __init__(self, config: NotifySinkConfig) -> None:
        super().__init__(config)
        self.delivered: List[Notification] = []

    async def deliver(self, notification: Notification) -> None:
        self.delivered.append(notification)
