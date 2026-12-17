from __future__ import annotations

# Standard library imports
import os
import signal
import time
from pathlib import Path
from typing import List

# First-party imports
from tests.harness.throttle.helpers import alive, finish
from tests.harness.throttle.repositories.helpers import (
    holders_in,
    pid_in,
    repository,
    run_hook,
    shared_state,
    signal_in,
    start_in,
    stop_in,
    timed_start_in,
    waiting_in,
)


class TestTwoRepositories:
    def test_they_share_the_cap_on_agents_running(self, tmp_path: Path, shared: Path) -> None:
        root_a, env_a = repository(tmp_path, "a", max_running=1)
        root_b, env_b = repository(tmp_path, "b")
        assert timed_start_in(root_a, env_a, "a1") < 5
        second = start_in(root_b, env_b, "b1")
        lines = waiting_in(root_b, env_b, "b1")
        assert lines[0].startswith("🚦 API throttle (TKT-35): 🤖 1/1 agents running")
        assert any(line.startswith("⏳ implementer b1 waits") and "1 of 1 agents running" in line for line in lines)
        time.sleep(0.5)
        assert second.poll() is None
        stop_in(root_a, env_a, "a1")
        finish(second)
        assert sorted(holders_in(shared)) == ["b1"]

    def test_they_share_the_cap_on_starts_per_minute(self, tmp_path: Path, shared: Path) -> None:
        root_a, env_a = repository(tmp_path, "a", max_starts_per_minute=2, start_window_s=2)
        root_b, env_b = repository(tmp_path, "b", max_starts_per_minute=2, start_window_s=2)
        started = time.monotonic()
        assert timed_start_in(root_a, env_a, "a1") < 1.5
        assert timed_start_in(root_b, env_b, "b1") < 1.5
        timed_start_in(root_a, env_a, "a2")
        assert 2 <= time.monotonic() - started < 10

    def test_a_rate_limit_answer_met_in_one_holds_the_other_s_next_start_for_its_delay(
        self, tmp_path: Path, shared: Path
    ) -> None:
        root_a, env_a = repository(tmp_path, "a")
        root_b, env_b = repository(tmp_path, "b")
        signalled = time.monotonic()
        signal_in(root_a, env_a, "a1", "rate_limit", "API Error: rate limited. Retry after 2 s.")
        assert shared_state(shared)["signal_delay_s"] == 2
        timed_start_in(root_b, env_b, "b1")
        assert 2 <= time.monotonic() - signalled < 6
        assert timed_start_in(root_b, env_b, "b2") < 1

    def test_an_answer_without_a_delay_holds_the_other_for_the_back_off_and_doubles_it(
        self, tmp_path: Path, shared: Path
    ) -> None:
        root_a, env_a = repository(tmp_path, "a", backoff_first_s=1, backoff_max_s=8)
        root_b, env_b = repository(tmp_path, "b", backoff_first_s=1, backoff_max_s=8)
        signalled = time.monotonic()
        signal_in(root_a, env_a, "a1", "overloaded", "API Error: overloaded")
        assert shared_state(shared)["backoff_s"] == 1
        timed_start_in(root_b, env_b, "b1")
        assert 1 <= time.monotonic() - signalled < 5
        signalled = time.monotonic()
        signal_in(root_b, env_b, "b1", "overloaded", "API Error: overloaded")
        assert shared_state(shared)["backoff_s"] == 2
        timed_start_in(root_a, env_a, "a2")
        assert 2 <= time.monotonic() - signalled < 6

    def test_a_running_agent_is_never_stopped_by_a_rate_limit_answer_met_in_the_other(
        self, tmp_path: Path, shared: Path
    ) -> None:
        root_a, env_a = repository(tmp_path, "a", max_running=2)
        root_b, env_b = repository(tmp_path, "b", max_running=2)
        assert timed_start_in(root_a, env_a, "a1") < 5
        holder = pid_in(shared, "a1")
        assert holder is not None
        signal_in(root_b, env_b, "b1", "rate_limit", "retry after 30")
        time.sleep(0.3)
        assert alive(holder)
        assert holders_in(shared) == {"a1": holder}

    def test_a_killed_holder_frees_its_slot_for_the_other_repository(self, tmp_path: Path, shared: Path) -> None:
        root_a, env_a = repository(tmp_path, "a", max_running=1)
        root_b, env_b = repository(tmp_path, "b", max_running=1)
        assert timed_start_in(root_a, env_a, "a1") < 5
        holder = pid_in(shared, "a1")
        assert holder is not None
        os.kill(holder, signal.SIGKILL)
        assert timed_start_in(root_b, env_b, "b1") < 2
        assert sorted(holders_in(shared)) == ["b1"]

    def test_the_stricter_settings_apply_to_both(self, tmp_path: Path, shared: Path) -> None:
        root_a, env_a = repository(tmp_path, "a", max_running=2)
        root_b, env_b = repository(tmp_path, "b", max_running=1)
        assert timed_start_in(root_b, env_b, "b1") < 5
        stop_in(root_b, env_b, "b1")
        assert timed_start_in(root_a, env_a, "a1") < 5
        second = start_in(root_a, env_a, "a2")
        lines = waiting_in(root_a, env_a, "a2")
        assert any(line.startswith("⏳ implementer a2 waits") and "1 of 1 agents running" in line for line in lines)
        stop_in(root_a, env_a, "a1")
        finish(second)

    def test_without_a_throttle_object_no_slot_is_taken_and_a_rate_limit_answer_still_holds(
        self, tmp_path: Path, shared: Path
    ) -> None:
        root_a, env_a = repository(tmp_path, "a", throttle=False)
        root_b, env_b = repository(tmp_path, "b", throttle=False)
        assert timed_start_in(root_a, env_a, "a1") < 5
        assert timed_start_in(root_b, env_b, "b1") < 5
        assert holders_in(shared) == {}
        signalled = time.monotonic()
        signal_in(root_a, env_a, "a1", "rate_limit", "API Error: rate limited. Retry after 2 s.")
        timed_start_in(root_b, env_b, "b2")
        assert 2 <= time.monotonic() - signalled < 6

    def test_the_state_lives_only_in_the_shared_folder(self, tmp_path: Path, shared: Path) -> None:
        root_a, env_a = repository(tmp_path, "a", max_running=2)
        root_b, env_b = repository(tmp_path, "b", max_running=2)
        assert timed_start_in(root_a, env_a, "a1") < 5
        assert timed_start_in(root_b, env_b, "b1") < 5
        assert (shared / "state.json").is_file()
        assert (shared / "running").is_dir()
        published: List[Path] = sorted((shared / "settings").glob("*.json"))
        assert len(published) == 2
        for root in (root_a, root_b):
            assert not (root / ".git" / "erp" / "locks" / "throttle").exists()
        assert run_hook(root_a, env_a, "status").stdout.startswith("🚦 API throttle (TKT-35): 🤖 2/2")
