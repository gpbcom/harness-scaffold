from __future__ import annotations

import io
from pathlib import Path
from typing import Callable, Dict, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe

ConsoleKit = Tuple[TerminalConsole, io.StringIO, io.StringIO]


@pytest.fixture
def make_console(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Callable[..., ConsoleKit]:
    """Return a builder of a console on StringIO streams that look like a terminal."""
    monkeypatch.chdir(tmp_path)

    def build(width: int = 120, no_color: bool = False) -> ConsoleKit:
        out = io.StringIO()
        keys = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment: Dict[str, str] = {"COLUMNS": str(width), "TERM": "xterm-256color"}
        if no_color:
            environment["NO_COLOR"] = "1"
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys)
        return TerminalConsole(probe), out, keys

    return build
