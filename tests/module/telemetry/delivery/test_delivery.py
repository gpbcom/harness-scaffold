from __future__ import annotations

import asyncio
import json
import logging
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Callable, Dict, Iterator, List, Optional

import pytest

from hscaffold.core.file.lock.lock import FileLock
from hscaffold.model.module.telemetry.enums import TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.delivery.delivery import TelemetryDelivery
from hscaffold.module.telemetry.queue.queue import TelemetryQueue

State = Dict[str, object]


def an_event(command: str = "init") -> TelemetryEvent:
    return TelemetryEvent.model_validate({"command": command, "outcome": "ok", "version": "1.0.0", "system": "linux"})


class TestTelemetryDelivery:
    @pytest.fixture
    def collector(self) -> Iterator[State]:
        state: State = {"status": 200, "delay_s": 0.0, "bodies": [], "headers": [], "during": None}

        def do_post(handler: BaseHTTPRequestHandler) -> None:
            length = int(handler.headers.get("Content-Length", "0"))
            bodies: List[bytes] = state["bodies"]  # type: ignore[assignment]
            headers: List[Dict[str, str]] = state["headers"]  # type: ignore[assignment]
            bodies.append(handler.rfile.read(length))
            headers.append({name: value for name, value in handler.headers.items()})
            during: Optional[Callable[[], None]] = state["during"]  # type: ignore[assignment]
            if during is not None:
                during()
            time.sleep(float(state["delay_s"]))  # type: ignore[arg-type]
            handler.send_response(int(state["status"]))  # type: ignore[call-overload]
            handler.send_header("Content-Length", "0")
            handler.end_headers()

        def quiet(handler: BaseHTTPRequestHandler, format: str, *args: str) -> None:
            return

        handler_class = type("Handler", (BaseHTTPRequestHandler,), {"do_POST": do_post, "log_message": quiet})
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler_class)
        Thread(target=server.serve_forever, daemon=True).start()
        state["address"] = f"http://127.0.0.1:{server.server_address[1]}"
        yield state
        server.shutdown()
        server.server_close()

    @pytest.fixture
    def queue(self, tmp_path: Path) -> TelemetryQueue:
        queue = TelemetryQueue(tmp_path / "project", home=tmp_path / "home")
        queue.set_consent(TelemetryConsent.GRANTED)
        return queue

    def test_the_queued_events_are_sent_in_one_post_with_exactly_four_fields(
        self, collector: State, queue: TelemetryQueue
    ) -> None:
        queue.add(an_event("init"))
        queue.add(an_event("spec"))
        delivery = TelemetryDelivery(queue, str(collector["address"]))
        asyncio.run(delivery.execute())
        assert len(collector["bodies"]) == 1  # type: ignore[arg-type]
        body = json.loads(collector["bodies"][0])  # type: ignore[index]
        assert list(body) == ["events"]
        assert [event["command"] for event in body["events"]] == ["init", "spec"]
        assert all(set(event) == {"command", "outcome", "version", "system"} for event in body["events"])

    def test_the_request_is_json_and_announces_only_hscaffold(self, collector: State, queue: TelemetryQueue) -> None:
        queue.add(an_event())
        asyncio.run(TelemetryDelivery(queue, str(collector["address"])).execute())
        headers = collector["headers"][0]  # type: ignore[index]
        assert headers["Content-Type"] == "application/json"
        assert headers["User-Agent"] == "hscaffold"

    def test_a_2xx_answer_drops_the_events_sent_and_the_next_run_sends_nothing(
        self, collector: State, queue: TelemetryQueue
    ) -> None:
        queue.add(an_event("init"))
        queue.add(an_event("spec"))
        first = TelemetryDelivery(queue, str(collector["address"]))
        asyncio.run(first.execute())
        assert first.delivered_count == 2
        assert queue.read().events == []
        second = TelemetryDelivery(queue, str(collector["address"]))
        asyncio.run(second.execute())
        assert second.delivered_count == 0
        assert len(collector["bodies"]) == 1  # type: ignore[arg-type]

    def test_an_event_added_while_the_request_is_in_flight_stays_in_the_queue(
        self, collector: State, queue: TelemetryQueue
    ) -> None:
        queue.add(an_event("init"))
        collector["during"] = lambda: queue.add(an_event("late"))
        delivery = TelemetryDelivery(queue, str(collector["address"]))
        asyncio.run(delivery.execute())
        assert delivery.delivered_count == 1
        assert [event.command for event in queue.read().events] == ["late"]

    def test_a_delivery_with_a_count_sends_only_the_oldest_events_and_leaves_the_rest_queued(
        self, collector: State, queue: TelemetryQueue
    ) -> None:
        queue.add(an_event("init"))
        queue.add(an_event("current"))
        delivery = TelemetryDelivery(queue, str(collector["address"]), event_count=1)
        asyncio.run(delivery.execute())
        assert len(collector["bodies"]) == 1  # type: ignore[arg-type]
        body = json.loads(collector["bodies"][0])  # type: ignore[index]
        assert [event["command"] for event in body["events"]] == ["init"]
        assert delivery.delivered_count == 1
        assert [event.command for event in queue.read().events] == ["current"]

    def test_an_empty_queue_makes_no_request(self, collector: State, queue: TelemetryQueue) -> None:
        delivery = TelemetryDelivery(queue, str(collector["address"]))
        asyncio.run(delivery.execute())
        assert collector["bodies"] == []
        assert delivery.delivered_count == 0

    def test_the_timeout_defaults_to_the_class_constant(self, queue: TelemetryQueue) -> None:
        assert TelemetryDelivery(queue, "http://127.0.0.1:1").timeout_s == TelemetryDelivery.TIMEOUT_S
        assert TelemetryDelivery(queue, "http://127.0.0.1:1", timeout_s=0.5).timeout_s == 0.5

    @pytest.mark.parametrize("kind", ["status-500", "closed-port", "slow-server"])
    def test_a_failed_delivery_raises_nothing_keeps_the_events_and_logs_nothing_above_info(
        self, kind: str, collector: State, queue: TelemetryQueue, caplog: pytest.LogCaptureFixture
    ) -> None:
        queue.add(an_event())
        address = str(collector["address"])
        timeout_s = 5.0
        if kind == "status-500":
            collector["status"] = 500
        elif kind == "slow-server":
            collector["delay_s"] = 1.0
            timeout_s = 0.2
        else:
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                address = f"http://127.0.0.1:{probe.getsockname()[1]}"
        delivery = TelemetryDelivery(queue, address, timeout_s=timeout_s)
        with caplog.at_level(logging.DEBUG):
            asyncio.run(delivery.execute())
        assert delivery.delivered_count == 0
        assert len(queue.read().events) == 1
        assert [record for record in caplog.records if record.levelno > logging.INFO] == []

    def test_nothing_is_sent_while_another_holder_has_the_delivery_lock(
        self, collector: State, queue: TelemetryQueue
    ) -> None:
        queue.add(an_event())
        other = FileLock(queue.folder / TelemetryDelivery.LOCK_NAME)
        assert other.try_acquire()
        try:
            delivery = TelemetryDelivery(queue, str(collector["address"]))
            asyncio.run(delivery.execute())
        finally:
            other.release()
        assert collector["bodies"] == []
        assert delivery.delivered_count == 0
        assert len(queue.read().events) == 1

    @pytest.mark.parametrize("status", [200, 500])
    def test_the_lock_is_released_after_a_success_and_after_a_failure(
        self, status: int, collector: State, queue: TelemetryQueue
    ) -> None:
        queue.add(an_event())
        collector["status"] = status
        asyncio.run(TelemetryDelivery(queue, str(collector["address"])).execute())
        probe = FileLock(queue.folder / TelemetryDelivery.LOCK_NAME)
        assert probe.try_acquire()
        probe.release()
