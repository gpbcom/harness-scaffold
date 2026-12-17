from __future__ import annotations

import io
from typing import Callable, Dict, List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe


@pytest.fixture
def terminal(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., Tuple[TerminalConsole, io.StringIO, io.StringIO]]:
    """Build a console over a scripted terminal: the typed lines in, the screen out.

    The ``mode`` is ``interactive``, ``plain`` (``NO_COLOR``), ``stdin-not-tty``, ``flag`` (``non_interactive=True``)
    or ``ci`` (``CI="1"``).
    """

    def build(lines: List[str], mode: str = "interactive") -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: mode != "stdin-not-tty")
        environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "120"}
        if mode == "plain":
            environment["NO_COLOR"] = "1"
        if mode == "ci":
            environment["CI"] = "1"
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=mode == "flag")
        return TerminalConsole(probe), out, keys

    return build
