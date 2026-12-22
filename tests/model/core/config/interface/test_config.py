from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.core.config.interface.exception import (
    SEInterfaceConfigInvalidDesignTokens,
    SEInterfaceConfigInvalidDevices,
    SEInterfaceConfigInvalidEngine,
    SEInterfaceConfigInvalidKind,
    SEInterfaceConfigInvalidName,
    SEInterfaceConfigInvalidScreensOwner,
    SEInterfaceConfigInvalidThemes,
    SEInvalidInterfaceConfigException,
)


class TestInterfaceConfig:
    FULL_YAML = """
name: backoffice
kind: web
devices:
  - desktop
  - name: watch
    width-px: 300
    height-px: 320
    scale-factor: 2.0
    mobile: true
themes:
  - light
  - high-contrast
design-tokens: frontend/tokens/tokens.json
screens-owner: F6
engine: electron
"""

    def test_defaults(self) -> None:
        config = InterfaceConfig.model_validate({"name": "backoffice", "kind": "web"})

        assert config.name == "backoffice"
        assert config.kind == InterfaceKind.WEB
        assert config.devices == [
            DeviceConfig.model_validate({"name": "mobile"}),
            DeviceConfig.model_validate({"name": "tablet"}),
            DeviceConfig.model_validate({"name": "desktop"}),
        ]
        assert config.themes == ["light", "dark"]
        assert config.design_tokens is None
        assert config.screens_owner is None
        assert config.engine is None
        assert InterfaceConfig.SECTION == "gui.interfaces"
        assert InterfaceConfig.NAME_PATTERN == r"^[A-Za-z0-9-]+$"
        assert InterfaceConfig.OWNER_PATTERN == r"^(F[1-9][0-9]*|T[0-9]{2})$"

    def test_full_valid_construction(self) -> None:
        config = InterfaceConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.name == "backoffice"
        assert config.kind == InterfaceKind.WEB
        assert [device.name for device in config.devices] == ["desktop", "watch"]
        assert (config.devices[0].width_px, config.devices[0].height_px) == (1440, 900)
        assert config.devices[1].mobile is True
        assert config.themes == ["light", "high-contrast"]
        assert config.design_tokens == "frontend/tokens/tokens.json"
        assert config.screens_owner == "F6"
        assert config.engine == InterfaceEngine.ELECTRON

    def test_a_web_interface_holds_the_desktop_and_mobile_devices_with_their_sizes(self) -> None:
        config = InterfaceConfig.model_validate({"name": "site", "kind": "web", "devices": ["desktop", "mobile"]})

        assert [(device.name, device.width_px, device.height_px) for device in config.devices] == [
            ("desktop", 1440, 900),
            ("mobile", 390, 844),
        ]

    def test_a_mapping_a_device_object_and_a_bare_name_are_read(self) -> None:
        device = DeviceConfig.model_validate({"name": "tablet"})

        config = InterfaceConfig.model_validate(
            {"name": "site", "kind": "web", "devices": [device, {"name": "mobile"}, "desktop"]}
        )

        assert config.devices[0] == device
        assert [item.name for item in config.devices] == ["tablet", "mobile", "desktop"]

    @pytest.mark.parametrize("kind", ["desktop", "mobile", "web"])
    def test_each_kind_is_accepted(self, kind: str) -> None:
        assert InterfaceConfig.model_validate({"name": "app", "kind": kind}).kind == InterfaceKind(kind)

    def test_a_terminal_kind_names_the_key_and_the_kinds_to_use(self) -> None:
        with pytest.raises(SEInterfaceConfigInvalidKind) as caught:
            InterfaceConfig.model_validate({"name": "app", "kind": "terminal"})

        assert caught.value.cause.startswith("Invalid gui.interfaces.kind: 'terminal'.")
        assert "gui.interfaces.kind" in caught.value.cause
        for kind in ("web", "mobile", "desktop"):
            assert kind in caught.value.action

    @pytest.mark.parametrize("value", ["", "Web", 5, True, ["web"]])
    def test_a_bad_kind_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEInterfaceConfigInvalidKind):
            InterfaceConfig.model_validate({"name": "app", "kind": value})

    def test_the_design_tokens_key_is_not_refused_as_a_credential(self) -> None:
        config = InterfaceConfig.model_validate({"name": "app", "kind": "web", "design-tokens": "tokens.json"})

        assert config.design_tokens == "tokens.json"

    @pytest.mark.parametrize("value", ["/abs/tokens.json", "../tokens.json", "a/../tokens.json", "a\\tokens.json"])
    def test_an_unsafe_design_tokens_path_is_refused(self, value: str) -> None:
        with pytest.raises(SEInterfaceConfigInvalidDesignTokens):
            InterfaceConfig.model_validate({"name": "app", "kind": "web", "design-tokens": value})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["a"]])
    def test_a_bad_design_tokens_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEInterfaceConfigInvalidDesignTokens):
            InterfaceConfig.model_validate({"name": "app", "kind": "web", "design-tokens": value})

    @pytest.mark.parametrize("value", ["F6", "F1", "F10", "T01", "T99"])
    def test_a_screens_owner_is_accepted(self, value: str) -> None:
        config = InterfaceConfig.model_validate({"name": "app", "kind": "web", "screens-owner": value})

        assert config.screens_owner == value

    @pytest.mark.parametrize("value", ["X1", "F0", "F", "T1", "T001", "f6", "", 6, True, ["F6"]])
    def test_a_bad_screens_owner_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEInterfaceConfigInvalidScreensOwner):
            InterfaceConfig.model_validate({"name": "app", "kind": "web", "screens-owner": value})

    @pytest.mark.parametrize(
        "devices",
        [
            ["mobile", "mobile"],
            ["mobile", {"name": "mobile"}],
            [],
            "mobile",
            5,
            True,
            {"name": "mobile"},
        ],
    )
    def test_a_bad_devices_list_is_refused(self, devices: JsonValue) -> None:
        with pytest.raises(SEInterfaceConfigInvalidDevices):
            InterfaceConfig.model_validate({"name": "app", "kind": "web", "devices": devices})

    @pytest.mark.parametrize(
        "themes",
        [[], ["light", "light"], ["bad theme"], ["a_b"], [""], [5], "light", 5, True],
    )
    def test_a_bad_themes_list_is_refused(self, themes: JsonValue) -> None:
        with pytest.raises(SEInterfaceConfigInvalidThemes):
            InterfaceConfig.model_validate({"name": "app", "kind": "web", "themes": themes})

    @pytest.mark.parametrize("key", ["devices", "themes", "design-tokens", "screens-owner", "engine"])
    def test_none_becomes_the_default(self, key: str) -> None:
        base: Dict[str, JsonValue] = {"name": "app", "kind": "web"}

        assert InterfaceConfig.model_validate({**base, key: None}) == InterfaceConfig.model_validate(base)

    @pytest.mark.parametrize(
        ("raw", "error_type"),
        [
            ({"name": "", "kind": "web"}, SEInterfaceConfigInvalidName),
            ({"name": "   ", "kind": "web"}, SEInterfaceConfigInvalidName),
            ({"name": "my app", "kind": "web"}, SEInterfaceConfigInvalidName),
            ({"name": "my_app", "kind": "web"}, SEInterfaceConfigInvalidName),
            ({"name": 5, "kind": "web"}, SEInterfaceConfigInvalidName),
            ({"name": True, "kind": "web"}, SEInterfaceConfigInvalidName),
            ({"name": "app", "kind": "terminal"}, SEInterfaceConfigInvalidKind),
            ({"name": "app", "kind": "web", "devices": []}, SEInterfaceConfigInvalidDevices),
            ({"name": "app", "kind": "web", "themes": []}, SEInterfaceConfigInvalidThemes),
            ({"name": "app", "kind": "web", "design-tokens": "/abs"}, SEInterfaceConfigInvalidDesignTokens),
            ({"name": "app", "kind": "web", "screens-owner": "X1"}, SEInterfaceConfigInvalidScreensOwner),
            ({"name": "app", "kind": "web", "engine": "flutter"}, SEInterfaceConfigInvalidEngine),
        ],
    )
    def test_rejects_bad_values(
        self, raw: Dict[str, JsonValue], error_type: Type[SEInvalidInterfaceConfigException]
    ) -> None:
        with pytest.raises(error_type):
            InterfaceConfig.model_validate(raw)

    @pytest.mark.parametrize("engine", ["browser", "electron", "tauri", "native"])
    def test_each_engine_is_accepted_as_text(self, engine: str) -> None:
        config = InterfaceConfig.model_validate({"name": "app", "kind": "desktop", "engine": engine})

        assert config.engine == InterfaceEngine(engine)

    @pytest.mark.parametrize("engine", list(InterfaceEngine))
    def test_each_engine_is_accepted_as_a_member(self, engine: InterfaceEngine) -> None:
        config = InterfaceConfig.model_validate({"name": "app", "kind": "desktop", "engine": engine})

        assert config.engine == engine

    @pytest.mark.parametrize("value", ["", "flutter", "Browser", 5, True, ["browser"]])
    def test_a_bad_engine_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEInterfaceConfigInvalidEngine):
            InterfaceConfig.model_validate({"name": "app", "kind": "desktop", "engine": value})

    def test_the_raw_mapping_passed_in_is_not_changed(self) -> None:
        devices: List[JsonValue] = ["mobile", {"name": "tablet"}]
        raw: Dict[str, JsonValue] = {"name": "app", "kind": "web", "devices": devices}

        InterfaceConfig.model_validate(raw)

        assert raw == {"name": "app", "kind": "web", "devices": ["mobile", {"name": "tablet"}]}

    def test_a_refused_value_is_an_invalid_interface_config_exception(self) -> None:
        with pytest.raises(SEInvalidInterfaceConfigException):
            InterfaceConfig.model_validate({"name": "app", "kind": "terminal"})

    def test_an_invalid_interface_config_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidInterfaceConfigException, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["design_tokens", "screens_owner", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            InterfaceConfig.model_validate({"name": "app", "kind": "web", key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = InterfaceConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"name", "kind", "devices", "themes", "design-tokens", "screens-owner", "engine"}
        assert set(dumped["devices"][0]) == {"name", "width-px", "height-px", "scale-factor", "mobile"}
        assert InterfaceConfig.model_validate(dumped) == config
        assert InterfaceConfig.model_validate(config) == config
