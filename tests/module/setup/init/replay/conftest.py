from __future__ import annotations

import io
from pathlib import Path
from typing import Callable

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe

VALID_TEXT = (
    "project:\n"
    "  name: demo\n"
    "  description: A demo project.\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
    "modules:\n"
    "  tickets: true\n"
    "  specs: true\n"
    "  board: true\n"
    "  rules: true\n"
    "  qa: true\n"
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def output() -> io.StringIO:
    return io.StringIO()


@pytest.fixture
def console(output: io.StringIO) -> TerminalConsole:
    probe = ModeProbe(
        environment={"NO_COLOR": "1"},
        stdout=output,
        stdin=io.StringIO(""),
        non_interactive=True,
    )
    return TerminalConsole(probe=probe)


@pytest.fixture
def valid_text() -> str:
    return VALID_TEXT


@pytest.fixture
def write_config(project: Path) -> Callable[..., Path]:
    def write(text: str = VALID_TEXT) -> Path:
        path = project / "harness.yaml"
        path.write_text(text, encoding="utf-8")
        return path

    return write
