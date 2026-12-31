from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class RecordingSink(NotifySink):
    """A sink that accepts every event and records each notification delivered to it."""

    def __init__(self) -> None:
        events = [event.value for event in NotifyEvent]
        super().__init__(NotifySinkConfig.model_validate({"kind": "command", "command": ["true"], "events": events}))
        self.delivered: List[Notification] = []

    async def deliver(self, notification: Notification) -> None:
        self.delivered.append(notification)
