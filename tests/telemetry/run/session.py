from __future__ import annotations

import contextlib
import io
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.telemetry import Telemetry


class CommandSession:
    """One project folder, one home folder and an environment, in which the real application runs in the process.

    ``run`` gives the exit code, the output and the duration. The text the terminal showed is in ``screen``.
    """

    DELIVERY_WAIT_S = 30.0

    def __init__(
        self,
        root: Path,
        monkeypatch: pytest.MonkeyPatch,
        project_name: str = "project",
        user_name: str = "home",
        variables: Optional[Dict[str, str]] = None,
    ) -> None:
        self.monkeypatch = monkeypatch
        self.project = root / project_name
        self.home = root / user_name
        self.project.mkdir(parents=True)
        self.home.mkdir(parents=True)
        self.variables: Dict[str, str] = {
            "TERM": "xterm-256color",
            "COLUMNS": "120",
            "NO_COLOR": "1",
            "HOME": str(self.home),
            "USERPROFILE": str(self.home),
            **(variables or {}),
        }
        self.screen = ""
        self.telemetry: Optional[Telemetry] = None
        self.applied: Set[str] = set()
        for name in ("CI", Telemetry.SWITCH_VARIABLE, Telemetry.COLLECTOR_VARIABLE):
            monkeypatch.delenv(name, raising=False)

    def write(self, relative: str, text: str) -> Path:
        """Write a file of the project."""
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_harness(
        self,
        telemetry: Optional[bool] = None,
        name: str = "demo-project",
        description: str = "A project for the telemetry tests",
    ) -> Path:
        """Write a valid harness.yaml, with the telemetry key only when it is given."""
        data: Dict[str, JsonValue] = {
            "project": {"name": name, "description": description},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        if telemetry is not None:
            data["telemetry"] = telemetry
        return self.write("harness.yaml", yaml.safe_dump(data))

    def queue(self) -> TelemetryQueue:
        """Give the queue of the project, in the home folder of the session."""
        return TelemetryQueue(self.project, self.home)

    def home_files(self) -> List[str]:
        """List what sits under ``.hscaffold`` of the home folder."""
        folder = self.home / ".hscaffold"
        if not folder.exists():
            return []
        return sorted(str(path.relative_to(self.home)) for path in folder.rglob("*"))

    def run(
        self,
        arguments: Sequence[str],
        answers: Sequence[str] = (),
        terminal: bool = True,
        wait_for_delivery: bool = True,
    ) -> Tuple[int, str, float]:
        """Run the application as one process would, and give its exit code, its output and its duration."""
        environment = dict(self.variables)
        for name, value in environment.items():
            self.monkeypatch.setenv(name, value)
        for name in self.applied - set(environment):
            self.monkeypatch.delenv(name, raising=False)
        self.applied = set(environment)
        self.monkeypatch.chdir(self.project)
        self.monkeypatch.setattr(sys, "argv", ["hscaffold", *arguments])
        screen = io.StringIO()
        keys = io.StringIO("".join(answer + "\n" for answer in answers))
        self.monkeypatch.setattr(screen, "isatty", lambda: terminal)
        self.monkeypatch.setattr(keys, "isatty", lambda: terminal)
        console = TerminalConsole(ModeProbe(environment=environment, stdout=screen, stdin=keys))
        telemetry = Telemetry(project=self.project, home=self.home, environment=environment, console=console)
        self.telemetry = telemetry
        command = HscaffoldCommand(telemetry=telemetry)
        out = io.StringIO()
        err = io.StringIO()
        code = 0
        started = time.perf_counter()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = int(telemetry.guard(ErrorReport(SecretMask()), command.application(), command.NAME))
            except SystemExit as error:
                code = error.code if isinstance(error.code, int) else (0 if error.code is None else 1)
        duration_s = time.perf_counter() - started
        self.screen = screen.getvalue()
        if wait_for_delivery:
            self.join()
        return code, out.getvalue() + err.getvalue(), duration_s

    def join(self) -> None:
        """Wait for the delivery thread of the last run, which makes a delivery certain."""
        if self.telemetry is not None and self.telemetry.delivery is not None:
            self.telemetry.delivery.join(timeout=self.DELIVERY_WAIT_S)
