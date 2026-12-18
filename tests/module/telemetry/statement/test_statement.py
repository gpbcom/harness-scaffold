from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily
from hscaffold.model.module.telemetry.event.event import TelemetryEvent
from hscaffold.module.telemetry.statement.statement import TelemetryStatement


class TestTelemetryStatement:
    ADDRESS = "https://collector.example.org/events"

    def a_console(self, monkeypatch: pytest.MonkeyPatch) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("")
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        return TerminalConsole(ModeProbe(environment={}, stdout=out, stdin=keys)), out

    def an_event(self) -> TelemetryEvent:
        return TelemetryEvent(
            command="spec-check", outcome=CommandOutcome.FAILED, version="7.8.9", system=SystemFamily.MACOS
        )

    def printed(self, monkeypatch: pytest.MonkeyPatch, address: Optional[str]) -> str:
        console, out = self.a_console(monkeypatch)
        TelemetryStatement(address, console).display(self.an_event())
        return out.getvalue()

    def letters(self, text: str) -> str:
        return re.sub(r"[^0-9A-Za-z]", "", text)

    def words(self, text: str) -> str:
        return " ".join(text.lower().split())

    def test_every_field_of_the_event_is_printed_with_its_description(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self.letters(self.printed(monkeypatch, self.ADDRESS))
        for name, field in TelemetryEvent.model_fields.items():
            assert self.letters(name) in shown
            assert field.description
            assert self.letters(field.description) in shown

    def test_the_example_is_printed_with_its_four_values(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self.letters(self.printed(monkeypatch, self.ADDRESS))
        event = self.an_event()
        for value in (event.command, event.outcome.value, event.version, event.system.value):
            assert self.letters(value) in shown

    @pytest.mark.parametrize("never", ["code", "path", "name", "content"])
    def test_it_says_that_no_code_path_name_or_content_is_sent(
        self, monkeypatch: pytest.MonkeyPatch, never: str
    ) -> None:
        shown = self.words(self.printed(monkeypatch, self.ADDRESS))
        assert "never" in shown or "no " in shown
        assert never in shown

    def test_the_address_of_the_collector_is_printed(self, monkeypatch: pytest.MonkeyPatch) -> None:
        shown = self.letters(self.printed(monkeypatch, self.ADDRESS))
        assert self.letters(self.ADDRESS) in shown

    def test_without_an_address_it_says_that_none_is_set_and_nothing_is_sent_yet(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        shown = self.words(self.printed(monkeypatch, None))
        assert "none" in shown or "no collector" in shown or "no address" in shown
        assert "nothing is sent yet" in shown
        assert "collector.example.org" not in shown

    def test_with_an_address_it_does_not_say_that_nothing_is_sent_yet(self, monkeypatch: pytest.MonkeyPatch) -> None:
        assert "nothing is sent yet" not in self.words(self.printed(monkeypatch, self.ADDRESS))

    def test_it_writes_no_file(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.chdir(tmp_path)
        self.printed(monkeypatch, self.ADDRESS)
        assert list(tmp_path.iterdir()) == []
