"""The API throttle shared by every Claude Code session of the machine (TKT-35, D41).

Several ticket runs start agents at once, each in its own session, on the same account: each keeps under its own
limits, but none knows what the others ask, so together they can pass the provider's rate limit and get HTTP 429
answers. Every hook here runs as Claude Code runs it, as a process of its own with its payload on stdin.
"""

from __future__ import annotations

# Standard library imports
import os
import signal
import time
from pathlib import Path
from typing import Dict, List

# First-party imports
from tests.harness.throttle.helpers import (
    a_session,
    alive,
    finish,
    holders,
    hook,
    payload,
    pid_of,
    start_hook,
    state,
    throttle_env,
    timed_start,
    wait_until_waiting,
)


class TestApiThrottle:
    def test_two_sessions_share_the_cap_on_agents_running(self, base: Path) -> None:
        env = throttle_env(base, max_running=2)
        first, second = start_hook(env, "a1"), start_hook(env, "a2")
        finish(first)
        finish(second)
        third = start_hook(env, "a3")
        lines = wait_until_waiting(env, "a3")
        assert lines[0].startswith("🚦 API throttle (TKT-35): 🤖 2/2 agents running")
        assert any(line.startswith("⏳ implementer a3 waits") and "2 of 2 agents running" in line for line in lines)
        time.sleep(0.5)
        assert third.poll() is None
        stopped = time.monotonic()
        assert hook(env, "stop", payload("a1")).returncode == 0
        finish(third)
        assert time.monotonic() - stopped < 10
        assert sorted(holders(base)) == ["a2", "a3"]

    def test_two_sessions_share_the_cap_on_agents_started_per_minute(self, base: Path) -> None:
        env = throttle_env(base, max_starts_per_minute=2, start_window_s=2)
        started = time.monotonic()
        hooks = [start_hook(env, f"a{n}") for n in range(1, 4)]
        ended: Dict[int, float] = {}
        while len(ended) < len(hooks) and time.monotonic() - started < 30:
            ended.update(
                {
                    n: time.monotonic() - started
                    for n, hook_process in enumerate(hooks)
                    if n not in ended and hook_process.poll() is not None
                }
            )
            time.sleep(0.01)
        for process in hooks:
            finish(process)
        times: List[float] = sorted(ended.values())
        assert times[1] < 1.5
        assert times[2] >= 1.5
        assert len(state(base)["starts"]) <= 2  # type: ignore[arg-type]

    def test_a_rate_limit_answer_holds_every_session_s_next_start_for_its_delay(self, base: Path) -> None:
        env = throttle_env(base)
        answer = payload("a1", error="rate_limit", last_assistant_message="API Error: rate limited. Retry after 2 s.")
        signalled = time.monotonic()
        assert hook(env, "signal", answer).returncode == 0
        assert state(base)["signal_error"] == "rate_limit"
        assert state(base)["signal_delay_s"] == 2
        timed_start(env, "a2")
        assert 2 <= time.monotonic() - signalled < 6
        assert timed_start(env, "a3") < 1

    def test_a_rate_limit_answer_without_a_delay_backs_off_and_doubles(self, base: Path) -> None:
        env = throttle_env(base, backoff_first_s=1, backoff_max_s=8)
        answer = payload("a1", error="overloaded", last_assistant_message="API Error: overloaded")
        signalled = time.monotonic()
        assert hook(env, "signal", answer).returncode == 0
        assert state(base)["backoff_s"] == 1
        assert hook(env, "signal", answer).returncode == 0
        assert state(base)["backoff_s"] == 1, "an answer met during a hold does not lengthen it"
        timed_start(env, "a2")
        assert 1 <= time.monotonic() - signalled < 5
        signalled = time.monotonic()
        assert hook(env, "signal", answer).returncode == 0
        assert state(base)["backoff_s"] == 2
        timed_start(env, "a3")
        assert 2 <= time.monotonic() - signalled < 6

    def test_a_hold_set_by_hand_holds_the_next_start(self, base: Path) -> None:
        env = throttle_env(base)
        signalled = time.monotonic()
        held = hook(env, "signal", options=["--error", "manual", "--delay-s", "2"])
        assert held.returncode == 0
        assert held.stdout == "No agent starts for 2 s.\n"
        assert state(base)["signal_error"] == "manual"
        timed_start(env, "a1")
        assert 2 <= time.monotonic() - signalled < 6

    def test_another_error_releases_the_agent_s_slot_and_holds_nothing(self, base: Path) -> None:
        env = throttle_env(base, max_running=1)
        assert timed_start(env, "a1") < 5
        assert hook(env, "signal", payload("a1", error="authentication_failed")).returncode == 0
        assert timed_start(env, "a2") < 5
        assert sorted(holders(base)) == ["a2"]
        assert not (base / "state" / "state.json").exists() or state(base)["cooldown_until"] == 0

    def test_a_running_agent_is_never_stopped_by_a_rate_limit_answer(self, base: Path) -> None:
        env = throttle_env(base, max_running=2)
        assert timed_start(env, "a1") < 5
        holder = pid_of(base, "a1")
        assert holder is not None
        assert (
            hook(env, "signal", payload("a2", error="rate_limit", last_assistant_message="retry after 30")).returncode
            == 0
        )
        time.sleep(0.3)
        assert alive(holder)
        assert holders(base) == {"a1": holder}

    def test_a_killed_holder_releases_its_slot(self, base: Path) -> None:
        env = throttle_env(base, max_running=1)
        assert timed_start(env, "a1") < 5
        holder = pid_of(base, "a1")
        assert holder is not None
        os.kill(holder, signal.SIGKILL)
        assert timed_start(env, "a2") < 2
        assert sorted(holders(base)) == ["a2"]

    def test_the_end_of_a_session_releases_the_slots_of_its_agents(self, base: Path) -> None:
        env = throttle_env(base, max_running=1)
        session = a_session(env, "a1")
        try:
            holder = pid_of(base, "a1")
            assert holder is not None
        finally:
            session.kill()
            session.wait(10)
            if session.stdout is not None:
                session.stdout.close()
        assert timed_start(env, "a2") < 5
        assert not alive(holder)

    def test_an_agent_held_past_the_wait_limit_starts_anyway(self, base: Path) -> None:
        env = throttle_env(base, max_running=1, wait_limit_s=1)
        assert timed_start(env, "a1") < 5
        second = start_hook(env, "a2")
        started = time.monotonic()
        err = finish(second)
        assert 0.8 <= time.monotonic() - started < 10
        assert "starts anyway" in err

    def test_the_throttle_turned_off_holds_no_agent(self, base: Path) -> None:
        env = {**throttle_env(base, max_running=1), "HS_THROTTLE": "0"}
        assert timed_start(env, "a1") < 5
        assert timed_start(env, "a2") < 5
        assert holders(base) == {}
