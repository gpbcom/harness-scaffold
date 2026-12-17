from __future__ import annotations

import io
from typing import Callable, Dict

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe


def _terminal_stream(monkeypatch: pytest.MonkeyPatch) -> io.StringIO:
    stream = io.StringIO()
    monkeypatch.setattr(stream, "isatty", lambda: True)
    return stream


def _terminal_console(monkeypatch: pytest.MonkeyPatch, environment: Dict[str, str]) -> TerminalConsole:
    probe = ModeProbe(
        environment=environment, stdout=_terminal_stream(monkeypatch), stdin=_terminal_stream(monkeypatch)
    )
    return TerminalConsole(probe=probe)


@pytest.fixture
def rich_console(monkeypatch: pytest.MonkeyPatch) -> Callable[[int], TerminalConsole]:
    """Build a rich console on a terminal of the given width."""

    def build(width: int) -> TerminalConsole:
        return _terminal_console(monkeypatch, {"TERM": "xterm-256color", "COLUMNS": str(width)})

    return build


@pytest.fixture
def no_color_console(monkeypatch: pytest.MonkeyPatch) -> Callable[[int], TerminalConsole]:
    """Build a console on a terminal where ``NO_COLOR`` is set, of the given width."""

    def build(width: int) -> TerminalConsole:
        return _terminal_console(monkeypatch, {"TERM": "xterm-256color", "COLUMNS": str(width), "NO_COLOR": "1"})

    return build


@pytest.fixture
def piped_console(monkeypatch: pytest.MonkeyPatch) -> Callable[[int], TerminalConsole]:
    """Build a plain console of the given width, as plain output is drawn once the width is known."""

    def build(width: int) -> TerminalConsole:
        environment = {"TERM": "xterm-256color", "COLUMNS": str(width)}
        probe = ModeProbe(
            environment=environment, stdout=_terminal_stream(monkeypatch), stdin=io.StringIO(), plain=True
        )
        return TerminalConsole(probe=probe)

    return build
