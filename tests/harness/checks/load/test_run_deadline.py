"""A run of ``checks.py`` never outlives its deadline, and still removes what it made (TKT-6, TKT-27, L-201).

On 2026-12-29 the engine suite took up to 1256 s, and the cap of one command, the only bound on a run, could not hold
three times that and still let two commands fit in the verifier's one Bash call of 7200 s. Each command now gets the
time left before the run's deadline, at most, so a long command may use more than half of the run.
"""

from __future__ import annotations

# Standard library imports
import subprocess
import sys
import time
from pathlib import Path

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.commands.checks_command import ChecksCommand
from bootstrap_harness.checks.load.heavy_slots import HeavySlots
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.ticket_verifier import TicketVerifier
from tests.harness.checks.load.helpers import (
    SLOT_HOLDER,
    SLOTS_ENV,
    SPAWNER,
    child_env,
    dead_within,
    kill_quietly,
    read_pid,
)
from tests.harness.checks.recording_commands import RecordingCommands

SLEEP = "import sys, time; time.sleep(float(sys.argv[1]))"
TOUCH = "import sys; open(sys.argv[1], 'w', encoding='utf-8').close()"


class TestRunDeadline:
    def test_a_second_command_gets_only_the_time_left(self, tmp_path: Path) -> None:
        runner = CheckCommands(deadline_s=3)
        assert runner.run([sys.executable, "-c", SLEEP, "1.5"], tmp_path)[0] == 0
        started = time.monotonic()
        code, output = runner.run([sys.executable, "-c", SLEEP, "60"], tmp_path)
        assert code == CheckCommands.TIMED_OUT_CODE, output
        assert time.monotonic() - started < 3, output
        assert "the time left before the run's deadline of 3 s" in output

    def test_a_run_never_outlives_its_deadline(self, tmp_path: Path) -> None:
        started = time.monotonic()
        runner = CheckCommands(deadline_s=2)
        codes = [runner.run([sys.executable, "-c", SLEEP, "1"], tmp_path)[0] for _ in range(4)]
        assert time.monotonic() - started < 2 + 1.5, codes
        assert codes[0] == 0
        assert codes[-1] == CheckCommands.TIMED_OUT_CODE

    def test_a_command_past_the_deadline_is_not_started(self, tmp_path: Path) -> None:
        runner = CheckCommands(deadline_s=0.1)
        time.sleep(0.2)
        marker = tmp_path / "started"
        code, output = runner.run([sys.executable, "-c", TOUCH, str(marker)], tmp_path)
        assert code == CheckCommands.TIMED_OUT_CODE
        assert "not started: the run's deadline of 0 s had passed" in output
        assert not marker.exists()

    def test_the_cleanup_still_runs_past_the_deadline(self, tmp_path: Path) -> None:
        runner = CheckCommands(deadline_s=0)
        marker = tmp_path / "cleaned"
        code, output = runner.tidy([sys.executable, "-c", TOUCH, str(marker)], tmp_path)
        assert code == 0, output
        assert marker.exists()

    def test_a_command_the_deadline_cuts_leaves_no_process_behind(self, tmp_path: Path) -> None:
        pid_file = tmp_path / "grandchild.pid"
        code, output = CheckCommands(deadline_s=1).run([sys.executable, "-c", SPAWNER, str(pid_file), "60"], tmp_path)
        grandchild = read_pid(pid_file)
        try:
            assert code == CheckCommands.TIMED_OUT_CODE, output
            assert dead_within(grandchild, 10)
        finally:
            kill_quietly(grandchild)

    def test_the_wait_for_a_slot_ends_at_the_deadline_with_a_verdict_for_the_person(self, tmp_path: Path) -> None:
        holder = subprocess.Popen(
            [sys.executable, "-c", SLOT_HOLDER, str(tmp_path), "T9.02", "60", str(tmp_path / "events.txt")],
            stdout=subprocess.PIPE,
            text=True,
            env=child_env(**{SLOTS_ENV: "1"}),
        )
        try:
            assert holder.stdout is not None
            assert holder.stdout.readline().strip() == "held"
            command = ChecksCommand()
            command.runner = CheckCommands(deadline_s=0.5)
            command.slots = HeavySlots(folder=tmp_path, slots=1, poll_s=0.02)
            command.verifier = TicketVerifier(RecordingCommands(), repository=tmp_path)
            started = time.monotonic()
            base = CheckBase(head="a" * 40, develop="b" * 40, merge_base="c" * 40, reason="")
            verdict = command.code_verdict("T9.01", "develop", [], base)
            assert time.monotonic() - started < 5
        finally:
            holder.kill()
            holder.wait(10)
            if holder.stdout is not None:
                holder.stdout.close()
        assert verdict["passed"] is False
        failures = verdict["failures"]
        assert isinstance(failures, list)
        assert len(failures) == 1, failures
        failure = failures[0]
        assert isinstance(failure, dict)
        assert failure["check"] == TicketVerifier.HEAVY_SLOT
        assert failure["environment"] is True
        assert "T9.02" in str(failure["detail"])
        assert (tmp_path / "docs" / "tickets" / "T9.01" / "tests-evidences" / "heavy-slot.txt").is_file()
