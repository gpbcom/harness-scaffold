from __future__ import annotations

from pathlib import Path

from hscaffold.module.telemetry.delivery.delivery import TelemetryDelivery
from hscaffold.module.telemetry.delivery.factory.factory import TelemetryDeliveryFactory
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


class TestTelemetryDeliveryFactory:
    def test_it_builds_a_new_delivery_each_time_with_its_inputs(self, tmp_path: Path) -> None:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        factory = TelemetryDeliveryFactory(queue, "http://collector.invalid", timeout_s=1.5, event_count=2)
        first = factory.create()
        second = factory.create()
        assert isinstance(first, TelemetryDelivery)
        assert first is not second
        assert (first.queue, first.address, first.timeout_s, first.event_count) == (
            queue,
            "http://collector.invalid",
            1.5,
            2,
        )

    def test_the_timeout_is_the_default_one_when_none_is_given(self, tmp_path: Path) -> None:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        delivery = TelemetryDeliveryFactory(queue, "http://collector.invalid").create()
        assert delivery.timeout_s == TelemetryDelivery.TIMEOUT_S
        assert delivery.event_count is None
