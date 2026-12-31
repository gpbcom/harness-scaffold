from __future__ import annotations

import asyncio
import json
import logging
import socket
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import List, NoReturn

import pytest

from hscaffold.engine.orchestrator.notify.ledger.ledger import NotifyLedgerFile
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification
from tests.engine.orchestrator.notify.failing_sink import FailingSink
from tests.engine.orchestrator.notify.recording_sink import RecordingSink


class TestNotifier:
    def a_sink_config(self, *events: NotifyEvent) -> NotifySinkConfig:
        chosen = events if events else (NotifyEvent.PLAN_TO_APPROVE,)
        return NotifySinkConfig.model_validate(
            {"kind": "command", "command": ["notify-send"], "events": [event.value for event in chosen]}
        )

    def a_config(self) -> OrchestratorNotifyConfig:
        return OrchestratorNotifyConfig.model_validate({"sinks": [self.a_sink_config()]})

    def a_notification(
        self, identifier: str = "0123456789abcdef", event: NotifyEvent = NotifyEvent.PLAN_TO_APPROVE
    ) -> Notification:
        return Notification(
            id=identifier,
            event=event,
            project="demo",
            ticket="T9.30",
            summary="The plan of T9.30 waits for your approval.",
            time=datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC),
        )

    def a_root(self, tmp_path: Path) -> Path:
        (tmp_path / ".git").mkdir()
        return tmp_path

    def a_ledger_path(self, root: Path) -> Path:
        return root / ".git" / "hscaffold" / "notify" / "sent.json"

    def warnings(self, caplog: pytest.LogCaptureFixture) -> List[logging.LogRecord]:
        return [record for record in caplog.records if record.levelno == logging.WARNING]

    def refuse(self, *arguments: str, **options: str) -> NoReturn:
        raise AssertionError("Nothing may be started or connected.")

    def test_without_the_key_nothing_is_written_started_or_connected(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self.a_root(tmp_path)
        monkeypatch.setattr(socket.socket, "connect", self.refuse)
        monkeypatch.setattr(socket, "create_connection", self.refuse)
        monkeypatch.setattr(asyncio, "create_subprocess_exec", self.refuse)

        delivered = asyncio.run(Notifier(root).send(self.a_notification()))

        assert delivered == []
        assert not self.a_ledger_path(root).exists()

    def test_with_no_sink_nothing_is_read_or_written(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)

        delivered = asyncio.run(Notifier(root, self.a_config(), sinks=[]).send(self.a_notification()))

        assert delivered == []
        assert not self.a_ledger_path(root).exists()

    def test_a_delivered_notification_is_recorded_as_sent(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        sink = RecordingSink(self.a_sink_config())
        notification = self.a_notification()

        delivered = asyncio.run(Notifier(root, self.a_config(), sinks=[sink]).send(notification))

        assert delivered == [notification.id]
        assert sink.delivered == [notification]
        assert json.loads(self.a_ledger_path(root).read_text(encoding="utf-8"))["sent"] == [notification.id]

    def test_a_moment_sent_once_is_not_sent_again(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        sink = RecordingSink(self.a_sink_config())
        notification = self.a_notification()
        asyncio.run(Notifier(root, self.a_config(), sinks=[sink]).send(notification))

        delivered = asyncio.run(Notifier(root, self.a_config(), sinks=[sink]).send(notification))

        assert delivered == []
        assert sink.delivered == [notification]

    def test_a_failing_sink_logs_a_warning_and_leaves_the_notification_to_retry(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self.a_root(tmp_path)
        sink = FailingSink(self.a_sink_config())
        notification = self.a_notification()

        with caplog.at_level(logging.WARNING):
            delivered = asyncio.run(Notifier(root, self.a_config(), sinks=[sink]).send(notification))

        ledger = NotifyLedgerFile(root).read()
        assert delivered == []
        assert ledger.retry == [notification]
        assert ledger.sent == []
        assert ledger.dropped == []
        assert sink.attempted == [notification]
        assert self.warnings(caplog)

    def test_a_notification_that_fails_twice_is_dropped_and_never_tried_again(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self.a_root(tmp_path)
        sink = FailingSink(self.a_sink_config())
        notification = self.a_notification()
        notifier = Notifier(root, self.a_config(), sinks=[sink])
        asyncio.run(notifier.send(notification))
        caplog.clear()

        with caplog.at_level(logging.WARNING):
            second = asyncio.run(notifier.send(notification))
        third = asyncio.run(notifier.send(notification))

        ledger = NotifyLedgerFile(root).read()
        assert second == []
        assert third == []
        assert ledger.dropped == [notification.id]
        assert ledger.retry == []
        assert ledger.sent == []
        assert sink.attempted == [notification, notification]
        assert self.warnings(caplog)

    def test_a_retried_notification_that_is_delivered_goes_to_sent(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        first = self.a_notification()
        second = self.a_notification("fedcba9876543210")
        failing = FailingSink(self.a_sink_config())
        asyncio.run(Notifier(root, self.a_config(), sinks=[failing]).send(first))
        recording = RecordingSink(self.a_sink_config())

        delivered = asyncio.run(Notifier(root, self.a_config(), sinks=[recording]).send(second))

        ledger = NotifyLedgerFile(root).read()
        assert sorted(delivered) == sorted([first.id, second.id])
        assert recording.delivered == [first, second]
        assert sorted(ledger.sent) == sorted([first.id, second.id])
        assert ledger.retry == []

    def test_a_sink_is_called_only_for_its_events(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        wanting = RecordingSink(self.a_sink_config(NotifyEvent.PLAN_TO_APPROVE))
        other = RecordingSink(self.a_sink_config(NotifyEvent.RUN_FAILED))
        notification = self.a_notification()

        asyncio.run(Notifier(root, self.a_config(), sinks=[wanting, other]).send(notification))

        assert wanting.delivered == [notification]
        assert other.delivered == []

    def test_an_unreadable_ledger_logs_a_warning_and_sends_nothing(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self.a_root(tmp_path)
        path = self.a_ledger_path(root)
        path.parent.mkdir(parents=True)
        path.write_text("{not json", encoding="utf-8")
        sink = RecordingSink(self.a_sink_config())

        with caplog.at_level(logging.WARNING):
            delivered = asyncio.run(Notifier(root, self.a_config(), sinks=[sink]).send(self.a_notification()))

        assert delivered == []
        assert sink.delivered == []
        assert path.read_text(encoding="utf-8") == "{not json"
        assert self.warnings(caplog)

    def test_the_sinks_default_to_those_of_the_configuration(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        received = tmp_path / "received.json"
        script = "import pathlib, sys; pathlib.Path(sys.argv[1]).write_text(sys.argv[-1], encoding='utf-8')"
        config = OrchestratorNotifyConfig.model_validate(
            {
                "sinks": [
                    {
                        "kind": "command",
                        "command": [sys.executable, "-c", script, str(received)],
                        "events": [NotifyEvent.PLAN_TO_APPROVE.value],
                    }
                ]
            }
        )
        notification = self.a_notification()

        delivered = asyncio.run(Notifier(root, config).send(notification))

        assert delivered == [notification.id]
        assert json.loads(received.read_text(encoding="utf-8"))["id"] == notification.id
