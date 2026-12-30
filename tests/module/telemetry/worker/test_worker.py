from __future__ import annotations

import logging
import threading
import time
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.worker.worker import TelemetryWorker
from tests.telemetry.collector.server import StandInCollector


class TestTelemetryWorker:
    LOGGER = "hscaffold.module.telemetry.worker.worker"

    def _queue(self, tmp_path: Path, commands: List[str]) -> TelemetryQueue:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        queue.set_consent(TelemetryConsent.GRANTED)
        for command in commands:
            event = TelemetryEvent(
                command=command, outcome=CommandOutcome.OK, version="0.1.0", system=SystemFamily.LINUX
            )
            assert queue.add(event)
        return queue

    def _queued(self, queue: TelemetryQueue) -> List[str]:
        return [event.command for event in queue.read().events]

    def _join(self, worker: TelemetryWorker) -> None:
        assert worker.thread is not None
        worker.thread.join(timeout=30.0)
        assert not worker.thread.is_alive()

    def test_execute_returns_at_once_while_a_slow_collector_is_still_answering(self, tmp_path: Path) -> None:
        collector = StandInCollector(delay_s=3.0)
        worker = TelemetryWorker(self._queue(tmp_path, ["doctor"]), collector.start())
        try:
            started = time.monotonic()
            worker.execute()
            elapsed_s = time.monotonic() - started
            assert elapsed_s < 1.0
            assert isinstance(worker.thread, threading.Thread)
            assert worker.thread.daemon
            assert worker.thread.is_alive()
            self._join(worker)
        finally:
            collector.close()

    @pytest.mark.parametrize(
        ("event_count", "sent", "kept"),
        [
            (2, ["doctor", "init"], ["validate"]),
            (None, ["doctor", "init", "validate"], []),
        ],
    )
    def test_the_oldest_events_are_delivered_and_dropped_and_the_later_ones_stay_queued(
        self, tmp_path: Path, event_count: Optional[int], sent: List[str], kept: List[str]
    ) -> None:
        collector = StandInCollector()
        queue = self._queue(tmp_path, ["doctor", "init", "validate"])
        worker = TelemetryWorker(queue, collector.start(), event_count=event_count)
        try:
            worker.execute()
            self._join(worker)
        finally:
            collector.close()
        assert [event["command"] for event in collector.events()] == sent
        assert self._queued(queue) == kept

    def test_a_closed_address_raises_nothing_and_the_events_stay_queued(self, tmp_path: Path) -> None:
        queue = self._queue(tmp_path, ["doctor"])
        worker = TelemetryWorker(queue, StandInCollector.closed_address())
        worker.execute()
        self._join(worker)
        assert self._queued(queue) == ["doctor"]

    def test_there_is_no_thread_before_initialize(self, tmp_path: Path) -> None:
        worker = TelemetryWorker(self._queue(tmp_path, []), StandInCollector.closed_address())
        assert worker.thread is None

    def test_initialize_builds_a_daemon_thread_without_starting_it(self, tmp_path: Path) -> None:
        worker = TelemetryWorker(self._queue(tmp_path, []), StandInCollector.closed_address())
        worker.initialize()
        assert isinstance(worker.thread, threading.Thread)
        assert worker.thread.daemon
        assert not worker.thread.is_alive()
        worker.close()

    def test_close_never_waits_for_the_thread(self, tmp_path: Path) -> None:
        collector = StandInCollector(delay_s=3.0)
        worker = TelemetryWorker(self._queue(tmp_path, ["doctor"]), collector.start())
        try:
            worker.initialize()
            worker.run()
            worker.close()
            assert worker.thread is not None
            assert worker.thread.is_alive()
            self._join(worker)
        finally:
            collector.close()

    def test_close_before_initialize_raises_nothing(self, tmp_path: Path) -> None:
        worker = TelemetryWorker(self._queue(tmp_path, []), StandInCollector.closed_address())
        worker.close()
        assert worker.thread is None

    def test_a_delivery_that_cannot_run_is_logged_once_by_its_error_type_and_raises_nothing(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        queue = self._queue(tmp_path, ["doctor"])
        worker = TelemetryWorker(queue, "not-an-address")
        with caplog.at_level(logging.INFO, logger=self.LOGGER):
            worker.execute()
            self._join(worker)
        lines = [
            record.getMessage()
            for record in caplog.records
            if record.name == self.LOGGER and record.levelno >= logging.INFO
        ]
        assert sorted(lines) == ["Ran TelemetryWorker.", "The delivery thread failed: ValueError."]
        assert self._queued(queue) == ["doctor"]

    def test_a_queue_whose_folder_is_a_file_raises_nothing_and_the_thread_ends(self, tmp_path: Path) -> None:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        queue.folder.parent.mkdir(parents=True)
        queue.folder.write_text("not a folder", encoding="utf-8")
        worker = TelemetryWorker(queue, StandInCollector.closed_address())
        worker.execute()
        self._join(worker)
        assert queue.folder.read_text(encoding="utf-8") == "not a folder"
