from __future__ import annotations

import io
from pathlib import Path
from typing import List, Optional, Tuple

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.consent.consent import TelemetryConsentFlow
from hscaffold.module.telemetry.exception import SETelemetryProjectMissingError, SETelemetryUnattendedError
from hscaffold.module.telemetry.queue.queue import TelemetryQueue


class TestTelemetryConsentFlow:
    PLAIN = "git:\n  host: github\n"
    ON = "git:\n  host: github\ntelemetry: true\n"

    def an_event(self) -> TelemetryEvent:
        return TelemetryEvent(
            command="spec-check", outcome=CommandOutcome.OK, version="7.8.9", system=SystemFamily.LINUX
        )

    def a_console(
        self, monkeypatch: pytest.MonkeyPatch, lines: List[str], tty: bool = True
    ) -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: tty)
        return TerminalConsole(ModeProbe(environment={}, stdout=out, stdin=keys)), out, keys

    def a_flow(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        lines: List[str],
        text: Optional[str] = PLAIN,
        tty: bool = True,
    ) -> Tuple[TelemetryConsentFlow, TelemetryQueue, io.StringIO, io.StringIO]:
        project = tmp_path / "project"
        project.mkdir()
        if text is not None:
            (project / "harness.yaml").write_text(text, encoding="utf-8")
        queue = TelemetryQueue(project, home=tmp_path / "home")
        console, out, keys = self.a_console(monkeypatch, lines, tty)
        flow = TelemetryConsentFlow(project, queue, self.an_event(), "https://collector.example.org", console)
        return flow, queue, out, keys

    def config_text(self, tmp_path: Path) -> str:
        return (tmp_path / "project" / "harness.yaml").read_text(encoding="utf-8")

    def test_turn_on_prints_the_statement_before_the_question(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, _, out, _ = self.a_flow(monkeypatch, tmp_path, ["n"])
        flow.turn_on()
        shown = out.getvalue()
        assert "spec-check" in shown
        assert TelemetryConsentFlow.QUESTION in shown
        assert shown.index("spec-check") < shown.index(TelemetryConsentFlow.QUESTION)

    def test_turn_on_writes_nothing_before_the_answer(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        flow, queue, _, keys = self.a_flow(monkeypatch, tmp_path, ["y"])
        seen: List[Tuple[str, bool, bool]] = []
        original = keys.readline

        def snoop(*args: int) -> str:
            seen.append((self.config_text(tmp_path), queue.path.exists(), queue.folder.parent.parent.exists()))
            return original(*args)

        monkeypatch.setattr(keys, "readline", snoop)
        flow.turn_on()
        assert seen
        assert all(state == (self.PLAIN, False, False) for state in seen)

    def test_yes_writes_the_key_and_records_the_consent(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        flow, queue, _, _ = self.a_flow(monkeypatch, tmp_path, ["y"])
        flow.turn_on()
        assert HarnessConfigFile().is_telemetry_on(tmp_path / "project" / "harness.yaml")
        assert yaml.safe_load(self.config_text(tmp_path))["telemetry"] is True
        assert queue.read().consent == TelemetryConsent.GRANTED

    @pytest.mark.parametrize("typed", ["n", "no", ""])
    def test_no_and_an_empty_line_leave_the_file_and_the_home_folder_as_they_were(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, typed: str
    ) -> None:
        flow, _, _, _ = self.a_flow(monkeypatch, tmp_path, [typed])
        flow.turn_on()
        assert self.config_text(tmp_path) == self.PLAIN
        assert not (tmp_path / "home").exists()

    def test_no_with_the_key_already_true_records_a_refusal(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, queue, _, _ = self.a_flow(monkeypatch, tmp_path, ["n"], text=self.ON)
        flow.turn_on()
        assert self.config_text(tmp_path) == self.ON
        assert queue.read().consent == TelemetryConsent.REFUSED

    def test_without_a_terminal_turn_on_is_refused_and_writes_nothing(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, _, out, _ = self.a_flow(monkeypatch, tmp_path, ["y"], tty=False)
        with pytest.raises(SETelemetryUnattendedError):
            flow.turn_on()
        assert self.config_text(tmp_path) == self.PLAIN
        assert not (tmp_path / "home").exists()
        assert out.getvalue() == ""

    def test_without_harness_yaml_turn_on_is_refused_before_anything_is_printed(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, _, out, _ = self.a_flow(monkeypatch, tmp_path, ["y"], text=None)
        with pytest.raises(SETelemetryProjectMissingError):
            flow.turn_on()
        assert out.getvalue() == ""
        assert not (tmp_path / "home").exists()

    def test_turn_off_writes_false_when_the_key_was_on_and_removes_the_record_and_its_events(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, queue, _, _ = self.a_flow(monkeypatch, tmp_path, [], text=self.ON)
        queue.set_consent(TelemetryConsent.GRANTED)
        assert queue.add(self.an_event())
        flow.turn_off()
        assert yaml.safe_load(self.config_text(tmp_path))["telemetry"] is False
        assert not HarnessConfigFile().is_telemetry_on(tmp_path / "project" / "harness.yaml")
        assert not queue.path.exists()
        assert queue.read().events == []

    def test_turn_off_changes_nothing_in_a_file_without_the_key(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, queue, _, _ = self.a_flow(monkeypatch, tmp_path, [])
        queue.set_consent(TelemetryConsent.GRANTED)
        flow.turn_off()
        assert self.config_text(tmp_path) == self.PLAIN
        assert not queue.path.exists()

    def test_turn_off_may_run_twice(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        flow, queue, _, _ = self.a_flow(monkeypatch, tmp_path, [], text=self.ON)
        flow.turn_off()
        once = self.config_text(tmp_path)
        flow.turn_off()
        assert self.config_text(tmp_path) == once
        assert not queue.path.exists()

    @pytest.mark.parametrize(
        ("typed", "answer", "consent"),
        [("y", True, TelemetryConsent.GRANTED), ("n", False, TelemetryConsent.REFUSED)],
    )
    def test_request_gives_the_answer_and_records_it_without_touching_the_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        typed: str,
        answer: bool,
        consent: TelemetryConsent,
    ) -> None:
        flow, queue, out, _ = self.a_flow(monkeypatch, tmp_path, [typed], text=self.ON)
        assert flow.request() is answer
        assert queue.read().consent == consent
        assert self.config_text(tmp_path) == self.ON
        assert out.getvalue().index("spec-check") < out.getvalue().index(TelemetryConsentFlow.QUESTION)

    def test_request_without_anyone_to_answer_gives_false_and_writes_nothing(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        flow, _, out, _ = self.a_flow(monkeypatch, tmp_path, ["y"], text=self.ON, tty=False)
        assert flow.request() is False
        assert out.getvalue() == ""
        assert self.config_text(tmp_path) == self.ON
        assert not (tmp_path / "home").exists()

    @pytest.mark.parametrize("typed", ["y", "n"])
    def test_request_never_writes_harness_yaml(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, typed: str
    ) -> None:
        flow, _, _, _ = self.a_flow(monkeypatch, tmp_path, [typed], text=self.ON)
        flow.request()
        assert self.config_text(tmp_path) == self.ON
