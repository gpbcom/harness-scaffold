from __future__ import annotations

from io import StringIO
from pathlib import Path

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from tests.module.ticket.schedule.gantt.helpers import a_sample_roadmap


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return a_sample_roadmap(tmp_path / "project")


@pytest.fixture
def output() -> StringIO:
    return StringIO()


@pytest.fixture
def console(output: StringIO) -> TerminalConsole:
    return TerminalConsole(ModeProbe(plain=True, stdout=output))
