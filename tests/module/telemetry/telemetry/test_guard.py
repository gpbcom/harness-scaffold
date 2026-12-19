from __future__ import annotations

import io
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.exception import SETelemetryBusyError, SETelemetryUnattendedError
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.telemetry import Telemetry
from tests.telemetry.collector.server import StandInCollector


class TestTelemetryGuard:
    ADDRESS = "http://127.0.0.1:9/events"
    OUTPUT = "THE OUTPUT OF THE COMMAND"

    def _telemetry(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        key: Optional[bool] = True,
        consent: Optional[TelemetryConsent] = TelemetryConsent.GRANTED,
        extra: Optional[Dict[str, str]] = None,
        tty: bool = True,
        out_tty: bool = True,
        lines: Optional[List[str]] = None,
        home: Optional[Path] = None,
    ) -> Tuple[Telemetry, io.StringIO, TelemetryQueue]:
        project = tmp_path / "project"
        home = home if home is not None else tmp_path / "home"
        project.mkdir(exist_ok=True)
        if key is not None:
            (project / "harness.yaml").write_text(f"telemetry: {str(key).lower()}\n", encoding="utf-8")
        queue = TelemetryQueue(project, home)
        if consent is not None:
            queue.set_consent(consent)
        environment: Dict[str, str] = {
            "TERM": "xterm-256color",
            "COLUMNS": "120",
            Telemetry.COLLECTOR_VARIABLE: self.ADDRESS,
        }
        environment.update(extra or {})
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines or []))
        monkeypatch.setattr(out, "isatty", lambda: out_tty)
        monkeypatch.setattr(keys, "isatty", lambda: tty)
        console = TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))
        telemetry = Telemetry(project=project, home=home, environment=environment, console=console)
        return telemetry, out, queue

    def _named(self, telemetry: Telemetry, out: io.StringIO, name: Optional[str] = "doctor") -> Callable[..., None]:
        def application(prog_name: str) -> None:
            telemetry.record_command(name)
            out.write(self.OUTPUT + "\n")

        return application

    def _event(self, command: str = "old") -> TelemetryEvent:
        return TelemetryEvent(command=command, outcome=CommandOutcome.OK, version="0.1.0", system=SystemFamily.LINUX)

    def _run(self, telemetry: Telemetry, application: Callable[..., None]) -> ExitCode:
        return telemetry.guard(ErrorReport(), application, "hscaffold")

    def test_the_code_of_the_application_is_returned(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        telemetry, out, _ = self._telemetry(tmp_path, monkeypatch)
        assert self._run(telemetry, self._named(telemetry, out)) == ExitCode.SUCCESS

    def test_an_se_exception_gives_its_exit_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        telemetry, _, _ = self._telemetry(tmp_path, monkeypatch)

        def application(prog_name: str) -> None:
            raise SETelemetryUnattendedError("Nobody can answer.", "Run it in a terminal.")

        assert self._run(telemetry, application) == ExitCode.USAGE

    @pytest.mark.parametrize("code", [0, 2, 3, 130])
    def test_a_system_exit_reaches_the_caller_with_its_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int
    ) -> None:
        telemetry, _, _ = self._telemetry(tmp_path, monkeypatch)

        def application(prog_name: str) -> None:
            sys.exit(code)

        with pytest.raises(SystemExit) as raised:
            self._run(telemetry, application)
        assert raised.value.code == code

    def test_another_exception_reaches_the_caller_unchanged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, _, _ = self._telemetry(tmp_path, monkeypatch)
        error = RuntimeError("boom")

        def application(prog_name: str) -> None:
            raise error

        with pytest.raises(RuntimeError) as raised:
            self._run(telemetry, application)
        assert raised.value is error

    def test_one_event_is_queued_for_a_named_command(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch)
        self._run(telemetry, self._named(telemetry, out))
        events = queue.read().events
        assert [(event.command, event.outcome) for event in events] == [("doctor", CommandOutcome.OK)]

    def test_an_event_queued_after_the_command_began_is_not_delivered_by_its_run(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        collector = StandInCollector()
        address = collector.start()
        try:
            telemetry, _, queue = self._telemetry(tmp_path, monkeypatch, extra={Telemetry.COLLECTOR_VARIABLE: address})
            queue.add(self._event("old"))

            def application(prog_name: str) -> None:
                queue.add(self._event("late"))
                telemetry.record_command("doctor")
                assert telemetry.delivery is not None
                telemetry.delivery.join(timeout=30.0)

            self._run(telemetry, application)
        finally:
            collector.close()
        assert [event["command"] for event in collector.events()] == ["old"]
        assert [event.command for event in queue.read().events] == ["late", "doctor"]

    @pytest.mark.parametrize("name", [None, ""])
    def test_no_event_is_queued_when_the_command_has_no_name(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: Optional[str]
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch)
        self._run(telemetry, self._named(telemetry, out, name))
        assert queue.read().events == []

    def test_a_command_that_is_never_named_queues_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, _, queue = self._telemetry(tmp_path, monkeypatch)
        self._run(telemetry, lambda prog_name: None)
        assert queue.read().events == []

    def test_an_exception_that_is_no_se_exception_counts_as_failed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, _, queue = self._telemetry(tmp_path, monkeypatch)

        def application(prog_name: str) -> None:
            telemetry.record_command("doctor")
            raise RuntimeError("boom")

        with pytest.raises(RuntimeError):
            self._run(telemetry, application)
        assert [event.outcome for event in queue.read().events] == [CommandOutcome.FAILED]

    def test_an_se_exception_counts_by_its_exit_code(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        telemetry, _, queue = self._telemetry(tmp_path, monkeypatch)

        def application(prog_name: str) -> None:
            telemetry.record_command("doctor")
            raise SETelemetryBusyError("Busy.", "Try again.")

        self._run(telemetry, application)
        assert [event.outcome for event in queue.read().events] == [CommandOutcome.FAILED]

    def test_a_system_exit_with_a_code_is_counted(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        telemetry, _, queue = self._telemetry(tmp_path, monkeypatch)

        def application(prog_name: str) -> None:
            telemetry.record_command("doctor")
            sys.exit(2)

        with pytest.raises(SystemExit):
            self._run(telemetry, application)
        assert [event.outcome for event in queue.read().events] == [CommandOutcome.REFUSED]

    def test_with_no_key_no_file_is_created_in_the_home_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, _ = self._telemetry(tmp_path, monkeypatch, key=None, consent=None)
        self._run(telemetry, self._named(telemetry, out))
        assert not (tmp_path / "home").exists()

    @pytest.mark.parametrize("key", [None, False])
    @pytest.mark.parametrize("tty", [True, False])
    def test_with_the_key_removed_or_false_the_record_of_an_earlier_run_is_deleted(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, key: Optional[bool], tty: bool
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, key=key, tty=tty)
        queue.add(self._event())
        assert queue.path.exists()
        self._run(telemetry, self._named(telemetry, out))
        assert not queue.path.exists()

    def test_with_the_variable_off_the_queued_events_are_deleted_and_nothing_is_queued(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, extra={Telemetry.SWITCH_VARIABLE: "off"})
        queue.add(self._event())
        self._run(telemetry, self._named(telemetry, out))
        assert queue.read().events == []

    def test_without_a_collector_address_nothing_is_queued(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, extra={Telemetry.COLLECTOR_VARIABLE: ""})
        self._run(telemetry, self._named(telemetry, out))
        assert queue.read().events == []

    def test_a_key_put_on_by_hand_shows_the_statement_and_asks_before_the_output(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, consent=None, lines=["y"])
        self._run(telemetry, self._named(telemetry, out))
        text = out.getvalue()
        assert text.count("Turn telemetry on?") == 1
        assert text.index("Turn telemetry on?") < text.index(self.OUTPUT)
        assert queue.read().consent == TelemetryConsent.GRANTED

    def test_a_refusal_is_recorded_and_the_question_is_not_asked_again(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, consent=None, lines=["n", "n"])
        self._run(telemetry, self._named(telemetry, out))
        self._run(telemetry, self._named(telemetry, out))
        assert out.getvalue().count("Turn telemetry on?") == 1
        assert queue.read().consent == TelemetryConsent.REFUSED

    def test_the_command_telemetry_never_asks(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, consent=None, lines=["y"])
        self._run(telemetry, self._named(telemetry, out, "telemetry"))
        assert "Turn telemetry on?" not in out.getvalue()
        assert queue.read().consent is None

    def test_it_never_asks_when_the_output_is_no_terminal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, queue = self._telemetry(tmp_path, monkeypatch, consent=None, lines=["y"], out_tty=False)
        self._run(telemetry, self._named(telemetry, out))
        assert "Turn telemetry on?" not in out.getvalue()
        assert queue.read().consent is None

    def test_an_end_of_input_at_the_question_does_not_stop_the_command(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry, out, _ = self._telemetry(tmp_path, monkeypatch, consent=None, lines=[])
        assert self._run(telemetry, self._named(telemetry, out)) == ExitCode.SUCCESS
        assert self.OUTPUT in out.getvalue()

    def test_a_home_folder_that_cannot_be_written_changes_neither_the_code_nor_the_result(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home-is-a-file"
        home.write_text("not a folder", encoding="utf-8")
        telemetry, out, _ = self._telemetry(tmp_path, monkeypatch, key=True, consent=None, home=home, lines=["y"])
        assert self._run(telemetry, self._named(telemetry, out)) == ExitCode.SUCCESS
        assert self.OUTPUT in out.getvalue()

    def test_a_home_folder_that_cannot_be_written_lets_an_exit_through(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home-is-a-file"
        home.write_text("not a folder", encoding="utf-8")
        telemetry, _, _ = self._telemetry(tmp_path, monkeypatch, key=True, consent=None, home=home, lines=["y"])

        def application(prog_name: str) -> None:
            telemetry.record_command("doctor")
            sys.exit(3)

        with pytest.raises(SystemExit) as raised:
            self._run(telemetry, application)
        assert raised.value.code == 3
