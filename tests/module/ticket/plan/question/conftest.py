from __future__ import annotations

# Standard library imports
import io
from typing import List, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe


def terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
    out = io.StringIO()
    keys = io.StringIO("".join(line + "\n" for line in lines))
    out.isatty = lambda: True  # type: ignore[method-assign]
    keys.isatty = lambda: True  # type: ignore[method-assign]
    environment = {"TERM": "xterm-256color", "COLUMNS": "400", "NO_COLOR": "1"}
    probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
    return TerminalConsole(probe), out
