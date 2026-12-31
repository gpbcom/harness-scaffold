from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from bootstrap_harness.record.wait_log import WaitLog
from bootstrap_harness.throttle.api_throttle import ApiThrottle
from bootstrap_harness.throttle.models.throttle_config import ThrottleConfig
from bootstrap_harness.throttle.throttle_state_file import ThrottleStateFile


def a_throttle(folder: Path) -> ApiThrottle:
    config = ThrottleConfig(
        max_running=0,
        max_starts_per_minute=0,
        start_window_s=60.0,
        backoff_first_s=30.0,
        backoff_max_s=600.0,
        wait_limit_s=30.0,
        max_hold_s=60.0,
        poll_s=0.02,
    )
    return ApiThrottle(config=config, state=ThrottleStateFile(folder))


class TestThrottleWaits:
    def test_the_wait_of_an_agent_held_back_is_kept(self, tmp_path: Path) -> None:
        throttle = a_throttle(tmp_path / "state")
        throttle.record_signal(tmp_path, "manual", "", delay_s=0.2)
        throttle.wait_to_start(tmp_path, "implementer a1", 1, "T9.01")
        kept = WaitLog(tmp_path / "state" / ApiThrottle.WAITS).read()
        assert [(row["agent"], row["ticket"]) for row in kept] == [("implementer a1", "T9.01")]
        assert kept[0]["waited_s"] >= 0.1  # type: ignore[operator]
        assert kept[0]["repository"] == str(tmp_path.resolve())

    def test_an_agent_that_starts_at_once_adds_nothing(self, tmp_path: Path) -> None:
        a_throttle(tmp_path / "state").wait_to_start(tmp_path, "implementer a1", 1)
        assert not (tmp_path / "state" / ApiThrottle.WAITS).exists()
