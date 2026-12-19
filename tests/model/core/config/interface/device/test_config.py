from __future__ import annotations

# Standard library imports
from typing import Dict, Tuple, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.device.exception import (
    SEDeviceConfigInvalidHeightPx,
    SEDeviceConfigInvalidMobile,
    SEDeviceConfigInvalidName,
    SEDeviceConfigInvalidScaleFactor,
    SEDeviceConfigInvalidWidthPx,
    SEDeviceConfigNoSize,
    SEInvalidDeviceConfigException,
)


class TestDeviceConfig:
    FULL_YAML = """
name: watch
width-px: 300
height-px: 320
scale-factor: 2.0
mobile: true
"""

    SIZE_ERRORS: Dict[str, Type[SEInvalidDeviceConfigException]] = {
        "width-px": SEDeviceConfigInvalidWidthPx,
        "height-px": SEDeviceConfigInvalidHeightPx,
    }

    def test_defaults(self) -> None:
        config = DeviceConfig.model_validate({"name": "mobile"})

        assert config.name == "mobile"
        assert (config.width_px, config.height_px) == (390, 844)
        assert config.scale_factor == 1.0
        assert config.mobile is False
        assert DeviceConfig.SECTION == "gui.interfaces.devices"
        assert DeviceConfig.NAME_PATTERN == r"^[A-Za-z0-9-]+$"
        assert DeviceConfig.WIDTH_PX_MIN == 1
        assert DeviceConfig.HEIGHT_PX_MIN == 1

    def test_full_valid_construction(self) -> None:
        config = DeviceConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.name == "watch"
        assert config.width_px == 300
        assert config.height_px == 320
        assert config.scale_factor == 2.0
        assert config.mobile is True

    def test_the_default_sizes_are_listed_in_order(self) -> None:
        assert DeviceConfig.DEFAULTS_PX == {"mobile": (390, 844), "tablet": (768, 1024), "desktop": (1440, 900)}
        assert list(DeviceConfig.DEFAULTS_PX) == ["mobile", "tablet", "desktop"]

    @pytest.mark.parametrize(
        ("name", "size"),
        [("mobile", (390, 844)), ("tablet", (768, 1024)), ("desktop", (1440, 900))],
    )
    def test_a_default_name_gets_its_size_when_none_is_given(self, name: str, size: Tuple[int, int]) -> None:
        config = DeviceConfig.model_validate({"name": name})

        assert (config.width_px, config.height_px) == size

    @pytest.mark.parametrize("key", ["width-px", "height-px"])
    def test_a_none_size_of_a_default_name_gets_its_size(self, key: str) -> None:
        config = DeviceConfig.model_validate({"name": "tablet", key: None})

        assert (config.width_px, config.height_px) == (768, 1024)

    def test_a_default_name_keeps_a_size_given_explicitly(self) -> None:
        config = DeviceConfig.model_validate({"name": "mobile", "width-px": 400})

        assert (config.width_px, config.height_px) == (400, 844)

    @pytest.mark.parametrize("missing", ["width-px", "height-px"])
    def test_a_device_with_a_missing_size_and_another_name_is_refused(self, missing: str) -> None:
        raw: Dict[str, JsonValue] = {"name": "watch", "width-px": 300, "height-px": 320}
        del raw[missing]

        with pytest.raises(SEDeviceConfigNoSize) as caught:
            DeviceConfig.model_validate(raw)

        assert "watch" in str(caught.value)

    @pytest.mark.parametrize("key", ["width-px", "height-px"])
    def test_a_none_size_with_another_name_is_refused(self, key: str) -> None:
        with pytest.raises(SEDeviceConfigNoSize) as caught:
            DeviceConfig.model_validate({"name": "watch", "width-px": 300, "height-px": 320, key: None})

        assert "watch" in str(caught.value)

    def test_the_message_of_a_missing_size_holds_the_device_name(self) -> None:
        with pytest.raises(SEDeviceConfigNoSize) as caught:
            DeviceConfig.model_validate({"name": "fridge"})

        assert "fridge" in caught.value.cause

    def test_the_raw_mapping_passed_in_is_not_changed(self) -> None:
        raw: Dict[str, JsonValue] = {"name": "mobile", "width-px": None}

        DeviceConfig.model_validate(raw)

        assert raw == {"name": "mobile", "width-px": None}

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises((SEHarnessConfigMissingKey, SEDeviceConfigInvalidName)):
            DeviceConfig.model_validate({"width-px": 300, "height-px": 320})

    @pytest.mark.parametrize("key", ["scale-factor", "mobile"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert DeviceConfig.model_validate({"name": "mobile", key: None}) == DeviceConfig.model_validate(
            {"name": "mobile"}
        )

    @pytest.mark.parametrize(
        ("raw", "error_type"),
        [
            ({"name": ""}, SEDeviceConfigInvalidName),
            ({"name": "   "}, SEDeviceConfigInvalidName),
            ({"name": "my phone"}, SEDeviceConfigInvalidName),
            ({"name": "my_phone"}, SEDeviceConfigInvalidName),
            ({"name": 5}, SEDeviceConfigInvalidName),
            ({"name": True}, SEDeviceConfigInvalidName),
            ({"name": ["mobile"]}, SEDeviceConfigInvalidName),
            ({"name": "mobile", "width-px": True}, SEDeviceConfigInvalidWidthPx),
            ({"name": "mobile", "width-px": 0}, SEDeviceConfigInvalidWidthPx),
            ({"name": "mobile", "width-px": -5}, SEDeviceConfigInvalidWidthPx),
            ({"name": "mobile", "width-px": "390"}, SEDeviceConfigInvalidWidthPx),
            ({"name": "mobile", "width-px": 2.5}, SEDeviceConfigInvalidWidthPx),
            ({"name": "mobile", "height-px": True}, SEDeviceConfigInvalidHeightPx),
            ({"name": "mobile", "height-px": 0}, SEDeviceConfigInvalidHeightPx),
            ({"name": "mobile", "height-px": -1}, SEDeviceConfigInvalidHeightPx),
            ({"name": "mobile", "height-px": "844"}, SEDeviceConfigInvalidHeightPx),
            ({"name": "mobile", "scale-factor": 0}, SEDeviceConfigInvalidScaleFactor),
            ({"name": "mobile", "scale-factor": -1.5}, SEDeviceConfigInvalidScaleFactor),
            ({"name": "mobile", "scale-factor": True}, SEDeviceConfigInvalidScaleFactor),
            ({"name": "mobile", "scale-factor": "2"}, SEDeviceConfigInvalidScaleFactor),
            ({"name": "mobile", "mobile": "yes"}, SEDeviceConfigInvalidMobile),
            ({"name": "mobile", "mobile": 1}, SEDeviceConfigInvalidMobile),
            ({"name": "mobile", "mobile": ["true"]}, SEDeviceConfigInvalidMobile),
        ],
    )
    def test_rejects_bad_values(
        self, raw: Dict[str, JsonValue], error_type: Type[SEInvalidDeviceConfigException]
    ) -> None:
        with pytest.raises(error_type):
            DeviceConfig.model_validate(raw)

    @pytest.mark.parametrize("key", ["width-px", "height-px"])
    @pytest.mark.parametrize("value", [True, False, 0, -1, "100", 1.5, [100]])
    def test_a_bad_size_is_refused_for_each_size(self, key: str, value: JsonValue) -> None:
        with pytest.raises(self.SIZE_ERRORS[key]):
            DeviceConfig.model_validate({"name": "watch", "width-px": 300, "height-px": 320, key: value})

    def test_the_smallest_size_is_accepted(self) -> None:
        config = DeviceConfig.model_validate({"name": "dot", "width-px": 1, "height-px": 1})

        assert (config.width_px, config.height_px) == (1, 1)

    def test_a_refused_value_is_an_invalid_device_config_exception(self) -> None:
        with pytest.raises(SEInvalidDeviceConfigException):
            DeviceConfig.model_validate({"name": "bad name"})

    def test_an_invalid_device_config_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidDeviceConfigException, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["width_px", "colour", "scale_factor"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            DeviceConfig.model_validate({"name": "mobile", key: 1})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = DeviceConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"name", "width-px", "height-px", "scale-factor", "mobile"}
        assert DeviceConfig.model_validate(dumped) == config
        assert DeviceConfig.model_validate(config) == config
