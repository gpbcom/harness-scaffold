"""No process a check starts outlives it: its whole process group is killed (TKT-27).

On 2026-12-01 a check that ran out of time was killed alone: its pytest-xdist workers, node and docker children kept
running, and a verifier relaunched ``checks.py`` in the background on top of them.
"""

from __future__ import annotations

# Standard library imports
import os
import signal
import subprocess
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from tests.harness.checks.load.helpers import (
    HARNESS_PROCESS,
    SPAWNER,
    child_env,
    dead_within,
    kill_quietly,
    read_pid,
)


class TestGroupRuns:
    def test_a_timed_out_command_s_grandchild_is_dead_afterwards(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CheckCommands, "TIMEOUT_S", 1)
        pid_file = tmp_path / "grandchild.pid"
        code, output = CheckCommands().run([sys.executable, "-c", SPAWNER, str(pid_file), "60"], tmp_path)
        grandchild = read_pid(pid_file)
        try:
            assert code == CheckCommands.TIMED_OUT_CODE, output
            assert dead_within(grandchild, 10)
        finally:
            kill_quietly(grandchild)

    def test_a_command_that_ends_leaves_no_child_behind(self, tmp_path: Path) -> None:
        pid_file = tmp_path / "grandchild.pid"
        code, output = CheckCommands().run([sys.executable, "-c", SPAWNER, str(pid_file), "0"], tmp_path)
        grandchild = read_pid(pid_file)
        try:
            assert code == 0, output
            assert dead_within(grandchild, 10)
        finally:
            kill_quietly(grandchild)

    @pytest.mark.parametrize("number", [signal.SIGTERM, signal.SIGKILL])
    def test_a_stopped_harness_process_takes_its_command_s_whole_group_with_it(
        self, tmp_path: Path, number: signal.Signals
    ) -> None:
        pid_file = tmp_path / "grandchild.pid"
        harness = subprocess.Popen(
            [sys.executable, "-c", HARNESS_PROCESS, SPAWNER, str(pid_file)],
            cwd=tmp_path,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=child_env(),
        )
        grandchild = read_pid(pid_file)
        try:
            os.kill(harness.pid, number)
            harness.wait(10)
            assert dead_within(grandchild, 15)
        finally:
            kill_quietly(grandchild)
            kill_quietly(harness.pid)
            harness.wait(10)

    def test_a_command_not_installed_is_exit_code_127(self, tmp_path: Path) -> None:
        code, output = CheckCommands().run(["erp-no-such-executable-xyz"], tmp_path)
        assert code == CheckCommands.NOT_FOUND_CODE
        assert "command not found" in output
