from __future__ import annotations

from typing import Dict, List, Type

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.notify.sink.command.command import CommandSink
from hscaffold.engine.orchestrator.notify.sink.sink import NotifySink
from hscaffold.engine.orchestrator.notify.sink.webhook.webhook import WebhookSink
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig


class TestNotifySink:
    SETTINGS: Dict[Type[NotifySink], Dict[str, JsonValue]] = {
        CommandSink: {"kind": "command", "command": ["notify-send", "{summary}"]},
        WebhookSink: {"kind": "webhook", "url-key": "notify-hook"},
    }

    def _sink(self, kind: Type[NotifySink], events: List[str]) -> NotifySink:
        return kind(NotifySinkConfig.model_validate({**self.SETTINGS[kind], "events": events}))

    def test_the_base_sink_cannot_be_built_without_a_way_to_deliver(self) -> None:
        config = NotifySinkConfig.model_validate({**self.SETTINGS[CommandSink], "events": ["run-failed"]})
        with pytest.raises(TypeError):
            NotifySink(config)  # type: ignore[abstract]

    @pytest.mark.parametrize("kind", [CommandSink, WebhookSink])
    @pytest.mark.parametrize(
        ("event", "accepted"),
        [
            (NotifyEvent.PLAN_TO_APPROVE, True),
            (NotifyEvent.RUN_FAILED, True),
            (NotifyEvent.FIX_PUSHED, False),
            (NotifyEvent.TOOL_NEEDS_INPUT, False),
        ],
    )
    def test_a_sink_accepts_only_the_events_of_its_config(
        self, kind: Type[NotifySink], event: NotifyEvent, accepted: bool
    ) -> None:
        sink = self._sink(kind, ["plan-to-approve", "run-failed"])
        assert sink.accepts(event) is accepted

    @pytest.mark.parametrize("kind", [CommandSink, WebhookSink])
    def test_each_sink_is_a_notify_sink(self, kind: Type[NotifySink]) -> None:
        assert isinstance(self._sink(kind, ["run-failed"]), NotifySink)
