from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.core.config.orchestrator.throttle.exception import (
    SEInvalidOrchestratorThrottleConfigException,
    SEOrchestratorThrottleConfigInvalidMaxHold,
    SEOrchestratorThrottleConfigInvalidMaxRunning,
    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute,
    SEOrchestratorThrottleConfigInvalidStartWindow,
    SEOrchestratorThrottleConfigInvalidWaitLimit,
)

KEYS: List[str] = ["max-running", "max-starts-per-minute", "start-window-s", "max-hold-s", "wait-limit-s"]


class TestOrchestratorThrottleConfig:
    def test_defaults(self) -> None:
        config = OrchestratorThrottleConfig()
        assert config.max_running == 10
        assert config.max_starts_per_minute == 10
        assert config.start_window_s == 60
        assert config.max_hold_s == 7200
        assert config.wait_limit_s == 1500
        assert OrchestratorThrottleConfig.SECTION == "orchestrator.throttle"

    def test_full_valid_construction(self) -> None:
        config = OrchestratorThrottleConfig.model_validate(
            {
                "max-running": 3,
                "max-starts-per-minute": 4,
                "start-window-s": 30,
                "max-hold-s": 100,
                "wait-limit-s": 50,
            }
        )
        assert config.max_running == 3
        assert config.max_starts_per_minute == 4
        assert config.start_window_s == 30
        assert config.max_hold_s == 100
        assert config.wait_limit_s == 50

    def test_none_becomes_the_default(self) -> None:
        data: Dict[str, JsonValue] = {key: None for key in KEYS}
        assert OrchestratorThrottleConfig.model_validate(data) == OrchestratorThrottleConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("max-running", True, SEOrchestratorThrottleConfigInvalidMaxRunning),
            ("max-running", "3", SEOrchestratorThrottleConfigInvalidMaxRunning),
            ("max-running", 2.5, SEOrchestratorThrottleConfigInvalidMaxRunning),
            ("max-running", -1, SEOrchestratorThrottleConfigInvalidMaxRunning),
            ("max-starts-per-minute", False, SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute),
            ("max-starts-per-minute", "3", SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute),
            ("max-starts-per-minute", 2.5, SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute),
            ("max-starts-per-minute", -1, SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute),
            ("start-window-s", True, SEOrchestratorThrottleConfigInvalidStartWindow),
            ("start-window-s", "60", SEOrchestratorThrottleConfigInvalidStartWindow),
            ("start-window-s", 1.5, SEOrchestratorThrottleConfigInvalidStartWindow),
            ("start-window-s", 0, SEOrchestratorThrottleConfigInvalidStartWindow),
            ("max-hold-s", True, SEOrchestratorThrottleConfigInvalidMaxHold),
            ("max-hold-s", "60", SEOrchestratorThrottleConfigInvalidMaxHold),
            ("max-hold-s", 1.5, SEOrchestratorThrottleConfigInvalidMaxHold),
            ("max-hold-s", 0, SEOrchestratorThrottleConfigInvalidMaxHold),
            ("wait-limit-s", True, SEOrchestratorThrottleConfigInvalidWaitLimit),
            ("wait-limit-s", "60", SEOrchestratorThrottleConfigInvalidWaitLimit),
            ("wait-limit-s", 1.5, SEOrchestratorThrottleConfigInvalidWaitLimit),
            ("wait-limit-s", 0, SEOrchestratorThrottleConfigInvalidWaitLimit),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            OrchestratorThrottleConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["colour", "max_running", "max_hold_s"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data: Dict[str, JsonValue] = {key: 3}
        with pytest.raises(SEHarnessConfigUnknownKey):
            OrchestratorThrottleConfig.model_validate(data)

    def test_round_trip(self) -> None:
        config = OrchestratorThrottleConfig.model_validate({"max-running": 2, "wait-limit-s": 10})
        dumped = config.model_dump()
        assert list(dumped) == KEYS
        assert OrchestratorThrottleConfig.model_validate(dumped) == config

    @pytest.mark.parametrize("key", ["max-running", "max-starts-per-minute"])
    def test_a_cap_of_zero_is_accepted_as_no_cap(self, key: str) -> None:
        assert OrchestratorThrottleConfig.model_validate({key: 0}).model_dump()[key] == 0

    @pytest.mark.parametrize(("first", "second", "expected"), [(0, 4, 4), (4, 0, 4), (0, 0, 0), (3, 5, 3), (5, 3, 3)])
    def test_the_stricter_cap_is_the_smallest_that_is_not_zero(self, first: int, second: int, expected: int) -> None:
        left = OrchestratorThrottleConfig.model_validate({"max-running": first, "max-starts-per-minute": first})
        right = OrchestratorThrottleConfig.model_validate({"max-running": second, "max-starts-per-minute": second})

        stricter = left.stricter(right)

        assert stricter.max_running == expected
        assert stricter.max_starts_per_minute == expected

    def test_the_stricter_settings_keep_the_longest_durations_of_either_side(self) -> None:
        left = OrchestratorThrottleConfig.model_validate({"start-window-s": 90, "max-hold-s": 100, "wait-limit-s": 500})
        right = OrchestratorThrottleConfig.model_validate({"start-window-s": 30, "max-hold-s": 900, "wait-limit-s": 40})

        stricter = left.stricter(right)

        assert stricter.start_window_s == 90
        assert stricter.max_hold_s == 900
        assert stricter.wait_limit_s == 500

    def test_taking_the_stricter_settings_leaves_both_operands_unchanged(self) -> None:
        left = OrchestratorThrottleConfig.model_validate({"max-running": 0, "max-hold-s": 100})
        right = OrchestratorThrottleConfig.model_validate({"max-running": 4, "max-hold-s": 900})

        stricter = left.stricter(right)

        assert stricter is not left
        assert stricter is not right
        assert left == OrchestratorThrottleConfig.model_validate({"max-running": 0, "max-hold-s": 100})
        assert right == OrchestratorThrottleConfig.model_validate({"max-running": 4, "max-hold-s": 900})

    @pytest.mark.parametrize(
        "error",
        [
            SEOrchestratorThrottleConfigInvalidMaxHold,
            SEOrchestratorThrottleConfigInvalidMaxRunning,
            SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute,
            SEOrchestratorThrottleConfigInvalidStartWindow,
            SEOrchestratorThrottleConfigInvalidWaitLimit,
        ],
    )
    def test_every_exception_is_an_invalid_throttle_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidOrchestratorThrottleConfigException)
        assert issubclass(error, SEInvalidModelException)
