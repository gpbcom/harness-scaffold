from __future__ import annotations

import inspect
import io
import time
from pathlib import Path
from typing import Callable, Dict, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.collector.server import StandInCollector


class TestTelemetryWorkerStart:
    OUTPUT = "THE OUTPUT OF THE COMMAND"
    WORKER_CLASS = "hscaffold.module.telemetry.worker.worker.TelemetryWorker"

    def _telemetry(self, root: Path, monkeypatch: pytest.MonkeyPatch, address: str) -> Tuple[Telemetry, io.StringIO]:
        project = root / "project"
        home = root / "home"
        project.mkdir(parents=True, exist_ok=True)
        (project / "harness.yaml").write_text("telemetry: true\n", encoding="utf-8")
        TelemetryQueue(project, home).set_consent(TelemetryConsent.GRANTED)
        environment: Dict[str, str] = {
            "TERM": "xterm-256color",
            "COLUMNS": "120",
            Telemetry.COLLECTOR_VARIABLE: address,
        }
        out = io.StringIO()
        keys = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        console = TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))
        telemetry = Telemetry(project=project, home=home, environment=environment, console=console)
        return telemetry, out

    def _queue_an_event(self, root: Path) -> None:
        event = TelemetryEvent(command="old", outcome=CommandOutcome.OK, version="0.1.0", system=SystemFamily.LINUX)
        TelemetryQueue(root / "project", root / "home").add(event)

    def _named(self, telemetry: Telemetry, out: io.StringIO, name: str = "doctor") -> Callable[..., None]:
        def application(prog_name: str) -> None:
            telemetry.record_command(name)
            out.write(self.OUTPUT + "\n")

        return application

    def _run(self, telemetry: Telemetry, application: Callable[..., None]) -> ExitCode:
        return telemetry.guard(ErrorReport(), application, "hscaffold")

    def test_queued_events_are_delivered_by_the_daemon_thread_of_a_worker(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        collector = StandInCollector()
        address = collector.start()
        try:
            telemetry, out = self._telemetry(tmp_path, monkeypatch, address)
            self._queue_an_event(tmp_path)
            self._run(telemetry, self._named(telemetry, out))
            worker = telemetry.worker
            assert worker is not None
            assert f"{type(worker).__module__}.{type(worker).__qualname__}" == self.WORKER_CLASS
            assert telemetry.delivery is not None
            assert telemetry.delivery is worker.thread
            assert telemetry.delivery.daemon
            telemetry.delivery.join(timeout=30.0)
        finally:
            collector.close()
        assert [event["command"] for event in collector.events()] == ["old"]

    def test_a_slow_collector_delays_neither_the_command_nor_changes_its_result(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        alone, alone_out = self._telemetry(tmp_path / "alone", monkeypatch, "")
        self._queue_an_event(tmp_path / "alone")
        alone_code = self._run(alone, self._named(alone, alone_out))
        collector = StandInCollector(delay_s=3.0)
        address = collector.start()
        try:
            telemetry, out = self._telemetry(tmp_path / "slow", monkeypatch, address)
            self._queue_an_event(tmp_path / "slow")
            start_s = time.monotonic()
            code = self._run(telemetry, self._named(telemetry, out))
            elapsed_s = time.monotonic() - start_s
            assert telemetry.worker is not None
            assert telemetry.delivery is not None
            telemetry.delivery.join(timeout=30.0)
        finally:
            collector.close()
        assert elapsed_s < 1.0
        assert code == alone_code
        assert out.getvalue() == alone_out.getvalue()

    @pytest.mark.parametrize(("queued", "name"), [(False, "doctor"), (True, "telemetry")])
    def test_no_worker_starts_without_a_queued_event_or_for_the_telemetry_command(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, queued: bool, name: str
    ) -> None:
        telemetry, out = self._telemetry(tmp_path, monkeypatch, StandInCollector.closed_address())
        if queued:
            self._queue_an_event(tmp_path)
        self._run(telemetry, self._named(telemetry, out, name))
        assert telemetry.worker is None
        assert telemetry.delivery is None

    @pytest.mark.parametrize("forbidden", ["Thread(", "asyncio", "TelemetryDeliveryFactory"])
    def test_the_source_of_telemetry_starts_no_thread_of_its_own(self, forbidden: str) -> None:
        source = Path(inspect.getfile(Telemetry)).read_text(encoding="utf-8")
        assert forbidden not in source

    def test_the_source_of_telemetry_builds_its_worker_through_the_factory(self) -> None:
        source = Path(inspect.getfile(Telemetry)).read_text(encoding="utf-8")
        assert "TelemetryWorkerFactory" in source
