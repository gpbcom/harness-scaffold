from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys
import time

# Third-party imports
import psutil
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.progress.session.session import SessionProbe


class TestSessionProbe:
    def test_the_process_that_asks_is_alive(self) -> None:
        assert SessionProbe().alive(os.getpid()) is True

    def test_a_run_without_a_session_process_is_not_alive(self) -> None:
        assert SessionProbe().alive(None) is False

    def test_a_process_that_ended_and_was_reaped_is_not_alive(self) -> None:
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        child.wait(timeout=60)

        assert SessionProbe().alive(child.pid) is False

    def test_a_session_is_alive_until_it_is_killed_and_the_probe_leaves_it_running(self) -> None:
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        try:
            assert SessionProbe().alive(child.pid) is True
            with pytest.raises(subprocess.TimeoutExpired):
                child.wait(timeout=0.5)
        finally:
            child.kill()
            child.wait(timeout=60)

        assert SessionProbe().alive(child.pid) is False

    @pytest.mark.skipif(sys.platform == "win32", reason="Windows has no zombie process")
    def test_a_process_that_ended_and_was_not_reaped_is_not_alive(self) -> None:
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        try:
            process = psutil.Process(child.pid)
            deadline = time.monotonic() + 60
            while process.status() != psutil.STATUS_ZOMBIE and time.monotonic() < deadline:
                time.sleep(0.01)
            assert process.status() == psutil.STATUS_ZOMBIE

            assert SessionProbe().alive(child.pid) is False
        finally:
            child.wait(timeout=60)
