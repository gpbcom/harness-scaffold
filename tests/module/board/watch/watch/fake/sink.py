from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent, NotifySinkKind
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class RecordingSink(NotifySink):
    """A sink that accepts every event and records each notification delivered to it."""

    def __init__(self) -> None:
        events = list(NotifyEvent)
        super().__init__(NotifySinkConfig(kind=NotifySinkKind.COMMAND, command=["true"], events=events))
        self.delivered: List[Notification] = []

    def events(self) -> List[NotifyEvent]:
        return [notification.event for notification in self.delivered]

    async def deliver(self, notification: Notification) -> None:
        self.delivered.append(notification)
