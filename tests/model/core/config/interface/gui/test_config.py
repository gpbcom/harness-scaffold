from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.core.config.interface.gui.exception import (
    SEGuiConfigInvalidDefaultLanguage,
    SEGuiConfigInvalidInterfaces,
    SEGuiConfigInvalidStates,
    SEInvalidGuiConfigException,
)
from hscaffold.model.core.config.interface.picture.mockup.config import MockupConfig
from hscaffold.model.core.config.interface.picture.screenshot.config import ScreenshotConfig


class TestGuiConfig:
    FULL_YAML: ClassVar[str] = """
interfaces:
  - {name: backoffice, kind: web, devices: [desktop, mobile]}
  - {name: field-app, kind: mobile, themes: [light]}
states: [normal, empty, read-only]
default-language: fr-CA
mockups:
  folder: docs/ux/mockups
screenshots:
  folder: docs/ux/screenshots
capture:
  locale: fr
  timeout-s: 10
"""

    DEFAULT_STATES: ClassVar[List[str]] = ["normal", "empty", "loading", "error", "read-only", "offline"]

    @staticmethod
    def interface(name: str) -> Dict[str, JsonValue]:
        return {"name": name, "kind": "web"}

    def test_defaults(self) -> None:
        config = GuiConfig.model_validate({})

        assert config.interfaces == []
        assert config.states == self.DEFAULT_STATES
        assert config.default_language == "en"
        assert config.mockups is None
        assert config.screenshots is None
        assert config.capture is None
        assert GuiConfig.SECTION == "gui"

    def test_full_valid_construction(self) -> None:
        config = GuiConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert [interface.name for interface in config.interfaces] == ["backoffice", "field-app"]
        assert all(isinstance(interface, InterfaceConfig) for interface in config.interfaces)
        assert config.states == ["normal", "empty", "read-only"]
        assert config.default_language == "fr-CA"
        assert isinstance(config.mockups, MockupConfig)
        assert config.mockups.folder == "docs/ux/mockups"
        assert isinstance(config.screenshots, ScreenshotConfig)
        assert config.screenshots.folder == "docs/ux/screenshots"
        assert config.capture == CaptureConfig.model_validate({"locale": "fr", "timeout-s": 10})

    @pytest.mark.parametrize("key", ["interfaces", "states", "default-language", "mockups", "screenshots", "capture"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert GuiConfig.model_validate({key: None}) == GuiConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("interfaces", "web", SEGuiConfigInvalidInterfaces),
            ("interfaces", 5, SEGuiConfigInvalidInterfaces),
            ("interfaces", {"name": "a", "kind": "web"}, SEGuiConfigInvalidInterfaces),
            ("states", "normal", SEGuiConfigInvalidStates),
            ("states", [], SEGuiConfigInvalidStates),
            ("states", [""], SEGuiConfigInvalidStates),
            ("states", ["bad state"], SEGuiConfigInvalidStates),
            ("states", ["a_b"], SEGuiConfigInvalidStates),
            ("states", [5], SEGuiConfigInvalidStates),
            ("states", ["normal", "normal"], SEGuiConfigInvalidStates),
            ("default-language", "", SEGuiConfigInvalidDefaultLanguage),
            ("default-language", "english", SEGuiConfigInvalidDefaultLanguage),
            ("default-language", "e", SEGuiConfigInvalidDefaultLanguage),
            ("default-language", "en_US", SEGuiConfigInvalidDefaultLanguage),
            ("default-language", 5, SEGuiConfigInvalidDefaultLanguage),
            ("default-language", True, SEGuiConfigInvalidDefaultLanguage),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidGuiConfigException]
    ) -> None:
        with pytest.raises(error_type):
            GuiConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["adopt", "default_language", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            GuiConfig.model_validate({key: {}})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = GuiConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(
            yaml.safe_dump(config.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=False)
        )

        assert set(dumped) == {"interfaces", "states", "default-language", "mockups", "screenshots", "capture"}
        assert GuiConfig.model_validate(dumped) == config

    def test_no_interface_is_not_declared(self) -> None:
        assert GuiConfig.model_validate({}).is_declared is False
        assert GuiConfig.model_validate({"interfaces": []}).is_declared is False

    def test_one_interface_is_declared(self) -> None:
        assert GuiConfig.model_validate({"interfaces": [self.interface("backoffice")]}).is_declared is True

    def test_two_interfaces_with_the_same_name_are_refused_and_named(self) -> None:
        data: Dict[str, JsonValue] = {"interfaces": [self.interface("backoffice"), self.interface("backoffice")]}

        with pytest.raises(SEGuiConfigInvalidInterfaces) as caught:
            GuiConfig.model_validate(data)

        assert "backoffice" in str(caught.value)

    def test_interfaces_with_different_names_are_kept_in_order(self) -> None:
        data: Dict[str, JsonValue] = {"interfaces": [self.interface("b"), self.interface("a")]}

        assert [interface.name for interface in GuiConfig.model_validate(data).interfaces] == ["b", "a"]

    def test_the_default_states_come_in_order(self) -> None:
        assert GuiConfig().states == self.DEFAULT_STATES

    @pytest.mark.parametrize("value", ["en", "fr", "fil", "fr-CA", "zh-Hant-TW"])
    def test_a_language_code_is_accepted(self, value: str) -> None:
        assert GuiConfig.model_validate({"default-language": value}).default_language == value

    def test_the_patterns_are_class_constants(self) -> None:
        assert GuiConfig.STATE_PATTERN == r"^[A-Za-z0-9-]+$"
        assert GuiConfig.LANGUAGE_PATTERN == r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"

    def test_a_mapping_becomes_a_capture_config(self) -> None:
        config = GuiConfig.model_validate({"capture": {"timezone": "Europe/Paris"}})

        assert isinstance(config.capture, CaptureConfig)
        assert config.capture.timezone == "Europe/Paris"

    def test_an_unknown_key_under_capture_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            GuiConfig.model_validate({"capture": {"colour": "red"}})

        assert "colour" in caught.value.cause
