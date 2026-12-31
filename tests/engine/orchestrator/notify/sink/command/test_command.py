from __future__ import annotations

import asyncio
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.engine.orchestrator.notify.exception import SENotifyError, SENotifySinkFailedError
from hscaffold.engine.orchestrator.notify.sink.command.command import CommandSink
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.engine.orchestrator.notify.notification.notification import Notification


class TestCommandSink:
    PROGRAM = Path(__file__).resolve().parents[1] / "stand_in_program.py"
    LOGGER = "hscaffold.engine.orchestrator.notify.sink.command.command"

    def _notification(self, ticket: Optional[str] = "T9.30", summary: str = "The plan awaits you.") -> Notification:
        return Notification(
            id="0123456789abcdef",
            event=NotifyEvent.PLAN_TO_APPROVE,
            project="demo",
            ticket=ticket,
            summary=summary,
            time=datetime(2026, 12, 30, 12, 0, tzinfo=UTC),
        )

    def _sink(self, command: List[str], timeout_s: Optional[float] = None) -> CommandSink:
        config = NotifySinkConfig.model_validate({"kind": "command", "command": command, "events": ["plan-to-approve"]})
        if timeout_s is None:
            return CommandSink(config)
        return CommandSink(config, timeout_s=timeout_s)

    def _command(self, record: Path, *arguments: str) -> List[str]:
        return [sys.executable, str(self.PROGRAM), str(record), *arguments]

    def _runs(self, record: Path) -> List[List[str]]:
        return [json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()]

    def test_the_program_runs_once_with_the_placeholders_filled_and_the_notification_last(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        notification = self._notification()
        sink = self._sink(self._command(record, "{summary}", "{event}", "{ticket}"))
        asyncio.run(sink.deliver(notification))
        assert self._runs(record) == [["The plan awaits you.", "plan-to-approve", "T9.30", notification.to_json()]]

    def test_a_placeholder_inside_an_argument_is_replaced_wherever_it_is(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        notification = self._notification()
        sink = self._sink(self._command(record, "--title={ticket}: {event} ({ticket})"))
        asyncio.run(sink.deliver(notification))
        assert self._runs(record) == [["--title=T9.30: plan-to-approve (T9.30)", notification.to_json()]]

    def test_a_notification_without_a_ticket_fills_the_placeholder_with_nothing(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        notification = self._notification(ticket=None)
        sink = self._sink(self._command(record, "ticket={ticket}"))
        asyncio.run(sink.deliver(notification))
        assert self._runs(record) == [["ticket=", notification.to_json()]]

    def test_the_arguments_never_go_through_a_shell(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        summary = "$(echo no) ; & | > 'quoted' \"twice\""
        notification = self._notification(summary=summary)
        asyncio.run(self._sink(self._command(record, "{summary}")).deliver(notification))
        assert self._runs(record) == [[summary, notification.to_json()]]

    def test_the_exit_code_is_logged_at_info(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        asyncio.run(self._sink(self._command(tmp_path / "runs.jsonl")).deliver(self._notification()))
        messages = [
            record.getMessage()
            for record in caplog.records
            if record.name == self.LOGGER and record.levelno == logging.INFO
        ]
        assert any("0" in message and "exit" in message.lower() for message in messages)

    def test_a_non_zero_exit_code_is_a_failed_sink(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        record = tmp_path / "runs.jsonl"
        sink = self._sink(self._command(record, "--exit", "7"))
        with pytest.raises(SENotifySinkFailedError):
            asyncio.run(sink.deliver(self._notification()))
        assert len(self._runs(record)) == 1
        own = [entry for entry in caplog.records if entry.name == self.LOGGER]
        assert any("7" in entry.getMessage() for entry in own)
        assert any(entry.levelno == logging.ERROR for entry in own)

    def test_a_missing_program_is_a_failed_sink(self, tmp_path: Path) -> None:
        sink = self._sink([str(tmp_path / "no-such-program")])
        with pytest.raises(SENotifySinkFailedError):
            asyncio.run(sink.deliver(self._notification()))

    def test_a_program_that_outlasts_the_timeout_is_a_failed_sink(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        sink = self._sink(self._command(record, "--sleep-s", "30"), timeout_s=1)
        with pytest.raises(SENotifySinkFailedError):
            asyncio.run(sink.deliver(self._notification()))
        assert not record.with_suffix(".done").exists()

    def test_the_failure_belongs_to_the_notify_family(self) -> None:
        assert issubclass(SENotifySinkFailedError, SENotifyError)
