from __future__ import annotations

import io
import itertools
from typing import Callable, Dict, List, NamedTuple, Optional

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe


class ConsoleKit(NamedTuple):
    console: TerminalConsole
    out: io.StringIO


@pytest.fixture
def make_console(monkeypatch: pytest.MonkeyPatch) -> Callable[..., ConsoleKit]:
    def build(tty: bool = False, columns: Optional[int] = None, no_color: bool = False) -> ConsoleKit:
        environment: Dict[str, str] = {"TERM": "xterm-256color"}
        if columns is not None:
            environment["COLUMNS"] = str(columns)
        if no_color:
            environment["NO_COLOR"] = "1"
        out = io.StringIO()
        stdin = io.StringIO()
        if tty:
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(stdin, "isatty", lambda: True)
        probe = ModeProbe(environment=environment, stdout=out, stdin=stdin)
        return ConsoleKit(TerminalConsole(probe), out)

    return build


@pytest.fixture
def fixed_clock() -> Callable[[], float]:
    return itertools.count(0.0, 0.25).__next__


@pytest.fixture
def listed_clock() -> Callable[[List[float]], Callable[[], float]]:
    def build(times: List[float]) -> Callable[[], float]:
        remaining = list(times)

        def clock() -> float:
            return remaining.pop(0) if len(remaining) > 1 else remaining[0]

        return clock

    return build
