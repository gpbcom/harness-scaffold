from __future__ import annotations

from pathlib import Path

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.worker.factory.factory import TelemetryWorkerFactory
from hscaffold.module.telemetry.worker.worker import TelemetryWorker


class TestTelemetryWorkerFactory:
    ADDRESS = "http://collector.invalid"

    def test_it_is_a_runnable_factory(self, tmp_path: Path) -> None:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        assert isinstance(TelemetryWorkerFactory(queue, self.ADDRESS), RunnableFactory)

    def test_it_builds_a_new_worker_each_time_with_its_inputs_and_not_initialised(self, tmp_path: Path) -> None:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        factory = TelemetryWorkerFactory(queue, self.ADDRESS, timeout_s=1.5, event_count=2)
        first = factory.create()
        second = factory.create()
        assert isinstance(first, TelemetryWorker)
        assert first is not second
        assert (first.queue, first.address, first.timeout_s, first.event_count) == (queue, self.ADDRESS, 1.5, 2)
        assert first.thread is None
        assert second.thread is None

    def test_the_timeout_and_the_event_count_are_left_unset_when_none_is_given(self, tmp_path: Path) -> None:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        worker = TelemetryWorkerFactory(queue, self.ADDRESS).create()
        assert worker.timeout_s is None
        assert worker.event_count is None
