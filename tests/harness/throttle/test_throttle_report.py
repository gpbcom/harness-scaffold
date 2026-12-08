from __future__ import annotations

# Standard library imports
import re
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.throttle.throttle_config_file import ThrottleConfigFile
from bootstrap_harness.throttle.throttle_report import ThrottleReport
from bootstrap_harness.throttle.throttle_state_file import ThrottleStateFile
from tests.harness.throttle.helpers import finish, hook, payload, start_hook, throttle_env, wait_until_waiting


class TestThrottleReport:
    def report(self, base: Path) -> ThrottleReport:
        config = ThrottleConfigFile(base / "harness.json").read()
        return ThrottleReport(config, ThrottleStateFile(base / "state"))

    def test_an_agent_waiting_for_the_throttle_shows_why_and_since_when(self, base: Path) -> None:
        env = throttle_env(base, max_running=1)
        assert hook(env, "start", payload("a1", "runner")).returncode == 0
        waiting = start_hook(env, "a2")
        wait_until_waiting(env, "a2")
        lines = self.report(base).lines(base)
        assert lines[0].startswith("🚦 API throttle (TKT-35): 🤖 1/1 agents running · ▶️ 1/∞ started in the last 60 s")
        assert lines[0].endswith("✅ no rate-limit hold")
        assert lines[1].startswith("⏳ implementer a2 waits for the API throttle since ")
        assert lines[1].endswith(": 1 of 1 agents running")
        assert hook(env, "stop", payload("a1")).returncode == 0
        finish(waiting)
        assert len(self.report(base).lines(base)) == 1

    def test_a_rate_limit_hold_shows_until_when_and_who_met_it(self, base: Path) -> None:
        env = throttle_env(base)
        answer = payload("a1", "runner", error="rate_limit", last_assistant_message="retry after 90 seconds")
        assert hook(env, "signal", answer).returncode == 0
        line = self.report(base).lines(base)[0]
        assert re.search(r"⏸️ rate-limit hold until \d\d:\d\d:\d\d \(1m[23]\ds left\)", line), line
        assert "left), rate_limit met by runner a1" in line

    def test_the_throttle_turned_off_says_so(self, base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HS_THROTTLE", "0")
        assert self.report(base).lines(base) == ["🚦 API throttle (TKT-35): off (HS_THROTTLE=0)"]
