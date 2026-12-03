"""At most ``HS_HEAVY_SLOTS`` heavy runs at once on one machine, the others queued (TKT-6, TKT-13, TKT-16).

On 2026-12-01, with one or two tickets verifying, each ``checks.py`` run and each of up to 8 workers' SubagentStop hooks
made a clean tree and ran its tests at once: the load reached 100 to 150 on 22 cores, and memory and swap filled up.
"""

from __future__ import annotations

# Standard library imports
import logging
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.load.heavy_slots import HeavySlots
from bootstrap_harness.checks.models.exceptions import SESlotWaitError
from tests.harness.checks.load.helpers import HELD_ENV, SLOT_HOLDER, SLOTS_ENV, child_env, events, most_at_once
from tests.harness.checks.pre_push.helpers import git


def start_holder(tmp_path: Path, name: str, hold_s: float) -> subprocess.Popen[str]:
    """Start a process that holds the one heavy-work slot of ``tmp_path`` as ``name``, once it holds it."""
    holder = subprocess.Popen(
        [sys.executable, "-c", SLOT_HOLDER, str(tmp_path), name, str(hold_s), str(tmp_path / "events.txt")],
        stdout=subprocess.PIPE,
        text=True,
        env=child_env(**{SLOTS_ENV: "1"}),
    )
    assert holder.stdout is not None
    assert holder.stdout.readline().strip() == "held"
    return holder


def stop(holder: subprocess.Popen[str]) -> None:
    """Kill a holder the test no longer needs."""
    holder.kill()
    holder.wait(10)
    if holder.stdout is not None:
        holder.stdout.close()


class TestHeavySlots:
    def test_a_run_beyond_the_slots_starts_only_once_another_ends(self, tmp_path: Path) -> None:
        log = tmp_path / "events.txt"
        runs: List[subprocess.Popen[str]] = []
        for name in ("first", "second", "third"):
            runs.append(
                subprocess.Popen(
                    [sys.executable, "-c", SLOT_HOLDER, str(tmp_path / "heavy"), name, "1.5", str(log)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    env=child_env(**{SLOTS_ENV: "2"}),
                )
            )
        outputs = [run.communicate(timeout=60) for run in runs]
        assert [run.returncode for run in runs] == [0, 0, 0], outputs
        assert most_at_once(log) == 2
        found = events(log)
        last_in = max(at for at, kind, _ in found if kind == "in")
        first_out = min(at for at, kind, _ in found if kind == "out")
        assert last_in >= first_out
        waited = [stderr for _, stderr in outputs if "waits" in stderr]
        assert len(waited) == 1
        assert "heavy-work slot" in waited[0]

    def test_a_slot_is_freed_when_its_holder_is_killed(self, tmp_path: Path) -> None:
        folder = tmp_path / "heavy"
        holder = subprocess.Popen(
            [sys.executable, "-c", SLOT_HOLDER, str(folder), "killed", "120", str(tmp_path / "events.txt")],
            stdout=subprocess.PIPE,
            text=True,
            env=child_env(**{SLOTS_ENV: "1"}),
        )
        try:
            assert holder.stdout is not None
            assert holder.stdout.readline().strip() == "held"
            os.kill(holder.pid, signal.SIGKILL)
        finally:
            holder.wait(10)
            if holder.stdout is not None:
                holder.stdout.close()
        with HeavySlots(folder=folder, slots=1, poll_s=0.05).held(folder, "checks.py T9.02") as waited:
            assert waited < 1.0

    def test_a_waiting_run_says_what_it_waits_for_and_who_holds_the_slot(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        holder = start_holder(tmp_path, "T9.01", 0.5)
        try:
            slots = HeavySlots(folder=tmp_path, slots=1, poll_s=0.02)
            with caplog.at_level(logging.WARNING), slots.held(tmp_path, "hook T9.03 worker") as waited:
                assert waited > 0.1
        finally:
            stop(holder)
        messages = [record.getMessage() for record in caplog.records]
        assert any(
            "hook T9.03 worker waits" in text and "heavy-work slot" in text and "T9.01" in text for text in messages
        ), messages

    def test_a_wait_limit_ends_the_wait_with_the_holders(self, tmp_path: Path) -> None:
        holder = start_holder(tmp_path, "T9.01", 60)
        try:
            started = time.monotonic()
            slots = HeavySlots(folder=tmp_path, slots=1, poll_s=0.02)
            with pytest.raises(SESlotWaitError) as raised, slots.held(tmp_path, "hook", wait_limit_s=0.2):
                pass
            assert time.monotonic() - started < 5
            assert "T9.01" in raised.value.holders
            assert not list(tmp_path.glob("waiting-*.txt"))
        finally:
            stop(holder)

    def test_a_run_under_a_slot_holder_takes_no_second_slot(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        holder = start_holder(tmp_path, "T9.01", 60)
        try:
            monkeypatch.setenv(HELD_ENV, str(tmp_path / "slot-1.lock"))
            with HeavySlots(folder=tmp_path, slots=1, poll_s=0.02).held(tmp_path, "nested", wait_limit_s=0.5) as waited:
                assert waited == 0.0
        finally:
            stop(holder)

    @pytest.mark.parametrize(("value", "slots"), [(None, 2), ("3", 3), ("1", 1), ("0", 2), ("many", 2)])
    def test_erp_heavy_slots_sets_the_number_of_slots(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str, slots: int
    ) -> None:
        if value is not None:
            monkeypatch.setenv(SLOTS_ENV, value)
        assert len(HeavySlots(folder=tmp_path).slot_paths(tmp_path)) == slots

    def test_the_slots_are_shared_by_every_worktree_in_git_s_common_directory(self, tmp_path: Path) -> None:
        main = tmp_path / "main"
        main.mkdir()
        git(main, "init", "-q", "-b", "develop")
        git(main, "commit", "-q", "--allow-empty", "-m", "start")
        git(main, "worktree", "add", "-q", str(tmp_path / "tree"), "-b", "feature/x")
        expected = (main / ".git" / "erp" / "locks" / "heavy").resolve()
        for root in (main, tmp_path / "tree"):
            folder = HeavySlots().lock_folder(root)
            assert folder is not None
            assert folder.resolve() == expected
