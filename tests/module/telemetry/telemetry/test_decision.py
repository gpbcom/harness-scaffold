from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.telemetry import Telemetry


class TestTelemetryDecision:
    ADDRESS = "http://127.0.0.1:9/events"

    def _telemetry(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        key: Optional[bool] = True,
        consent: Optional[TelemetryConsent] = TelemetryConsent.GRANTED,
        extra: Optional[Dict[str, str]] = None,
        tty: bool = True,
    ) -> Telemetry:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir(exist_ok=True)
        if key is not None:
            (project / "harness.yaml").write_text(f"telemetry: {str(key).lower()}\n", encoding="utf-8")
        if consent is not None:
            TelemetryQueue(project, home).set_consent(consent)
        environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "120"}
        environment.update(extra or {})
        out = io.StringIO()
        keys = io.StringIO("")
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: tty)
        console = TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))
        return Telemetry(project=project, home=home, environment=environment, console=console)

    def test_it_is_active_with_the_key_the_consent_a_terminal_and_no_switch(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert self._telemetry(tmp_path, monkeypatch).is_active() is True

    def test_it_is_inactive_without_the_key(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        assert self._telemetry(tmp_path, monkeypatch, key=None).is_active() is False

    def test_it_is_inactive_with_the_key_false(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        assert self._telemetry(tmp_path, monkeypatch, key=False).is_active() is False

    @pytest.mark.parametrize("consent", [None, TelemetryConsent.REFUSED])
    def test_it_is_inactive_without_a_granted_consent(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, consent: Optional[TelemetryConsent]
    ) -> None:
        assert self._telemetry(tmp_path, monkeypatch, consent=consent).is_active() is False

    def test_it_is_inactive_when_the_input_is_no_terminal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert self._telemetry(tmp_path, monkeypatch, tty=False).is_active() is False

    def test_it_is_inactive_when_ci_is_set(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        assert self._telemetry(tmp_path, monkeypatch, extra={"CI": "true"}).is_active() is False

    @pytest.mark.parametrize("value", ["off", "OFF", "Off", "false", "no", "0"])
    def test_a_switch_value_that_means_off_turns_it_off(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str
    ) -> None:
        telemetry = self._telemetry(tmp_path, monkeypatch, extra={Telemetry.SWITCH_VARIABLE: value})
        assert telemetry.is_active() is False

    @pytest.mark.parametrize("key", [None, False])
    def test_the_switch_on_alone_never_turns_it_on(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, key: Optional[bool]
    ) -> None:
        telemetry = self._telemetry(tmp_path, monkeypatch, key=key, extra={Telemetry.SWITCH_VARIABLE: "on"})
        assert telemetry.is_active() is False

    def test_the_switch_on_does_not_stop_it_when_everything_else_holds(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        telemetry = self._telemetry(tmp_path, monkeypatch, extra={Telemetry.SWITCH_VARIABLE: "on"})
        assert telemetry.is_active() is True

    @pytest.mark.parametrize("address", ["http://example.com/events", "https://example.com:8443/in"])
    def test_the_collector_is_the_address_for_http_and_https(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, address: str
    ) -> None:
        telemetry = self._telemetry(tmp_path, monkeypatch, extra={Telemetry.COLLECTOR_VARIABLE: address})
        assert telemetry.collector() == address

    @pytest.mark.parametrize("address", [None, "", "file:///x", "http://", "https:///path", "ftp://example.com/x"])
    def test_the_collector_is_none_without_a_usable_address(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, address: Optional[str]
    ) -> None:
        extra: Dict[str, str] = {} if address is None else {Telemetry.COLLECTOR_VARIABLE: address}
        assert self._telemetry(tmp_path, monkeypatch, extra=extra).collector() is None

    @pytest.mark.parametrize(
        ("code", "outcome"),
        [
            (0, CommandOutcome.OK),
            (2, CommandOutcome.REFUSED),
            (130, CommandOutcome.REFUSED),
            (1, CommandOutcome.FAILED),
            (3, CommandOutcome.FAILED),
            (255, CommandOutcome.FAILED),
        ],
    )
    def test_an_event_maps_the_exit_code_to_its_outcome(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int, outcome: CommandOutcome
    ) -> None:
        event = self._telemetry(tmp_path, monkeypatch).build_event("doctor", code)
        assert event.command == "doctor"
        assert event.outcome == outcome

    def test_an_event_holds_the_installed_version_and_a_system_family(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        event = self._telemetry(tmp_path, monkeypatch).build_event("doctor", 0)
        assert event.version == PackageVersion().read()
        assert isinstance(event.system, SystemFamily)

    def test_an_event_holds_exactly_four_fields(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        event = self._telemetry(tmp_path, monkeypatch).build_event("doctor", 0)
        fields: List[str] = list(event.model_dump(mode="json"))
        assert fields == ["command", "outcome", "version", "system"]

    def test_building_it_creates_no_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._telemetry(tmp_path, monkeypatch, key=None, consent=None)
        assert not (tmp_path / "home").exists()
