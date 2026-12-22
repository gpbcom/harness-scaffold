from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from tests.module.lifecycle.tty import TtyProbe


@pytest.fixture
def calls(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return the file the stand-in tool writes its calls to, outside the project."""
    return tmp_path_factory.mktemp("calls") / "calls.txt"


@pytest.fixture
def probe() -> TtyProbe:
    """Return a plain probe whose output the console collects."""
    return TtyProbe(interactive=False)


@pytest.fixture
def console(probe: TtyProbe) -> TerminalConsole:
    """Return a console on the probe."""
    return TerminalConsole(probe=probe)
