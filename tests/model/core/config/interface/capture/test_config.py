from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.capture.exception import (
    SECaptureConfigInvalidClock,
    SECaptureConfigInvalidDriver,
    SECaptureConfigInvalidLocale,
    SECaptureConfigInvalidTimeoutS,
    SECaptureConfigInvalidTimezone,
    SEInvalidCaptureConfigException,
)


class TestCaptureConfig:
    FULL_YAML = """
clock: "2030-02-03T04:05:06Z"
locale: fr-CA
timezone: Europe/Paris
timeout-s: 60
driver: my.driver_2
"""

    def test_defaults(self) -> None:
        config = CaptureConfig.model_validate({})

        assert config.clock == "2026-01-15T09:00:00Z"
        assert config.locale == "en"
        assert config.timezone == "UTC"
        assert config.timeout_s == 30
        assert config.driver == "playwright"
        assert CaptureConfig.DEFAULT_DRIVER == "playwright"
        assert CaptureConfig.DRIVER_PATTERN == r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
        assert CaptureConfig.SECTION == "gui.capture"
        assert CaptureConfig.CLOCK_PATTERN == r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
        assert CaptureConfig.LOCALE_PATTERN == r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
        assert CaptureConfig.TIMEZONE_PATTERN == r"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$"
        assert CaptureConfig.TIMEOUT_S_MIN == 1

    def test_full_valid_construction(self) -> None:
        config = CaptureConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.clock == "2030-02-03T04:05:06Z"
        assert config.locale == "fr-CA"
        assert config.timezone == "Europe/Paris"
        assert config.timeout_s == 60
        assert config.driver == "my.driver_2"

    @pytest.mark.parametrize("key", ["clock", "locale", "timezone", "timeout-s", "driver"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert CaptureConfig.model_validate({key: None}) == CaptureConfig()

    @pytest.mark.parametrize(
        ("raw", "error_type"),
        [
            ({"clock": "2026-01-15"}, SECaptureConfigInvalidClock),
            ({"clock": "2026-01-15T09:00:00"}, SECaptureConfigInvalidClock),
            ({"clock": "2026-01-15T09:00:00+01:00"}, SECaptureConfigInvalidClock),
            ({"clock": ""}, SECaptureConfigInvalidClock),
            ({"clock": 5}, SECaptureConfigInvalidClock),
            ({"clock": True}, SECaptureConfigInvalidClock),
            ({"locale": "english"}, SECaptureConfigInvalidLocale),
            ({"locale": "e"}, SECaptureConfigInvalidLocale),
            ({"locale": "en_US"}, SECaptureConfigInvalidLocale),
            ({"locale": ""}, SECaptureConfigInvalidLocale),
            ({"locale": 5}, SECaptureConfigInvalidLocale),
            ({"timezone": ""}, SECaptureConfigInvalidTimezone),
            ({"timezone": "   "}, SECaptureConfigInvalidTimezone),
            ({"timezone": "Europe//Paris"}, SECaptureConfigInvalidTimezone),
            ({"timezone": "/UTC"}, SECaptureConfigInvalidTimezone),
            ({"timezone": 5}, SECaptureConfigInvalidTimezone),
            ({"timeout-s": 0}, SECaptureConfigInvalidTimeoutS),
            ({"timeout-s": -3}, SECaptureConfigInvalidTimeoutS),
            ({"timeout-s": True}, SECaptureConfigInvalidTimeoutS),
            ({"timeout-s": "30"}, SECaptureConfigInvalidTimeoutS),
            ({"timeout-s": 2.5}, SECaptureConfigInvalidTimeoutS),
            ({"driver": ""}, SECaptureConfigInvalidDriver),
            ({"driver": "   "}, SECaptureConfigInvalidDriver),
            ({"driver": True}, SECaptureConfigInvalidDriver),
            ({"driver": False}, SECaptureConfigInvalidDriver),
            ({"driver": 5}, SECaptureConfigInvalidDriver),
            ({"driver": 2.5}, SECaptureConfigInvalidDriver),
            ({"driver": "-playwright"}, SECaptureConfigInvalidDriver),
            ({"driver": ".hidden"}, SECaptureConfigInvalidDriver),
            ({"driver": "my driver"}, SECaptureConfigInvalidDriver),
            ({"driver": "my/driver"}, SECaptureConfigInvalidDriver),
        ],
    )
    def test_rejects_bad_values(
        self, raw: Dict[str, JsonValue], error_type: Type[SEInvalidCaptureConfigException]
    ) -> None:
        with pytest.raises(error_type):
            CaptureConfig.model_validate(raw)

    @pytest.mark.parametrize("key", ["timeout_s", "timeoutS", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            CaptureConfig.model_validate({key: 1})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = CaptureConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"clock", "locale", "timezone", "timeout-s", "driver"}
        assert CaptureConfig.model_validate(dumped) == config
        assert CaptureConfig.model_validate(config) == config

    def test_a_string_is_stripped(self) -> None:
        config = CaptureConfig.model_validate({"locale": " fr ", "timezone": " UTC "})

        assert (config.locale, config.timezone) == ("fr", "UTC")

    def test_a_driver_name_is_stripped(self) -> None:
        assert CaptureConfig.model_validate({"driver": " playwright "}).driver == "playwright"

    @pytest.mark.parametrize("name", ["my.driver_2", "other-driver", "2captures"])
    def test_a_third_party_driver_name_is_kept(self, name: str) -> None:
        assert CaptureConfig.model_validate({"driver": name}).driver == name

    def test_the_smallest_timeout_is_accepted(self) -> None:
        assert CaptureConfig.model_validate({"timeout-s": 1}).timeout_s == 1

    def test_an_invalid_capture_config_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidCaptureConfigException, SEInvalidModelException)
