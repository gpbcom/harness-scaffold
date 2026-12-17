from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.setup.check.machine.probe.probe import MachineProbe

needs_posix = pytest.mark.skipif(sys.platform == "win32", reason="The fake program is a shell script")


class TestMachineProbe:
    def program(self, tmp_path: Path, body: str) -> str:
        script = tmp_path / "program"
        script.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        script.chmod(0o755)
        return str(script)

    def executed(self, argv: List[str], timeout_s: float = 10) -> MachineProbe:
        probe = MachineProbe(argv, timeout_s)
        asyncio.run(probe.execute())
        return probe

    def test_it_is_an_async_runnable(self) -> None:
        assert isinstance(MachineProbe(["git"], 1), AsyncRunnable)

    def test_nothing_is_known_before_it_runs(self) -> None:
        probe = MachineProbe(["git", "--version"], 1)
        assert (probe.exit_code, probe.output, probe.process) == (None, "", None)

    @needs_posix
    def test_the_exit_code_and_the_stripped_output_are_kept(self, tmp_path: Path) -> None:
        probe = self.executed([self.program(tmp_path, "echo '  tool 1.2.3  '\necho noise >&2")])
        assert probe.exit_code == 0
        assert probe.output == "tool 1.2.3"

    @needs_posix
    def test_a_failing_program_keeps_its_exit_code(self, tmp_path: Path) -> None:
        probe = self.executed([self.program(tmp_path, "exit 5")])
        assert probe.exit_code == 5
        assert probe.output == ""

    def test_a_program_that_cannot_start_raises_nothing_and_has_no_exit_code(self, tmp_path: Path) -> None:
        probe = self.executed([str(tmp_path / "missing")])
        assert probe.exit_code is None
        assert probe.process is None

    @needs_posix
    def test_a_program_that_takes_too_long_is_killed_and_has_no_exit_code(self, tmp_path: Path) -> None:
        probe = self.executed([self.program(tmp_path, "exec sleep 30")], timeout_s=0.2)
        assert probe.exit_code is None
        assert probe.process is not None
        assert probe.process.returncode is not None

    @needs_posix
    def test_the_arguments_reach_the_program(self, tmp_path: Path) -> None:
        probe = self.executed([self.program(tmp_path, 'echo "$1"'), "--version"])
        assert probe.output == "--version"

    def test_close_before_initialize_is_safe(self) -> None:
        asyncio.run(MachineProbe(["git"], 1).close())
