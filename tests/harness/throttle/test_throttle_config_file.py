from __future__ import annotations

# Standard library imports
import json
import logging
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.throttle.throttle_config_file import ThrottleConfigFile
from tests.harness.throttle.helpers import ROOT


class TestThrottleConfigFile:
    def test_the_repository_s_defaults_cap_the_agents_and_end_a_wait_before_the_hook_s_timeout(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("HS_THROTTLE_SETTINGS", raising=False)
        config = ThrottleConfigFile().read()
        written = json.loads((ROOT / ".claude" / "harness.json").read_text(encoding="utf-8"))["throttle"]
        assert config.max_running == written["max_running"] > 0
        assert config.max_starts_per_minute == written["max_starts_per_minute"] > 0
        assert config.start_window_s == 60
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        timeouts = [hook["timeout"] for entry in settings["hooks"]["SubagentStart"] for hook in entry["hooks"]]
        assert timeouts
        assert all(config.wait_limit_s < timeout for timeout in timeouts)

    def test_a_file_without_the_throttle_sets_no_cap_and_keeps_the_back_off(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.json"
        path.write_text(json.dumps({"repo": "owner/name"}), encoding="utf-8")
        config = ThrottleConfigFile(path).read()
        assert (config.max_running, config.max_starts_per_minute) == (0, 0)
        assert (config.backoff_first_s, config.backoff_max_s) == (30, 600)

    @pytest.mark.parametrize("value", [-1, "ten", True, None])
    def test_a_wrong_value_falls_back_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, value: JsonTypes.Value
    ) -> None:
        path = tmp_path / "harness.json"
        path.write_text(json.dumps({"throttle": {"max_running": value, "poll_s": 1}}), encoding="utf-8")
        with caplog.at_level(logging.WARNING):
            config = ThrottleConfigFile(path).read()
        assert config.max_running == 0
        assert config.poll_s == 1
        assert any("Invalid throttle.max_running" in record.getMessage() for record in caplog.records)
