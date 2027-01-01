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
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.core.config.spec.enums import SpecChangeFormat
from hscaffold.model.core.config.spec.exception import (
    SEInvalidSpecsConfigException,
    SESpecsConfigInvalidChangeFormat,
    SESpecsConfigInvalidOwners,
    SESpecsConfigInvalidRetro,
)
from hscaffold.model.core.config.spec.retro.config import SpecsRetroConfig
from hscaffold.model.core.entry.text.text import TextEntry


class TestSpecsConfig:
    FULL_YAML = """
owners:
  src/billing: F3
  src/hscaffold/core: T07
retro:
  folder: docs/retro
  gate: false
change-format: delta
"""

    def test_defaults(self) -> None:
        config = SpecsConfig.model_validate({})

        assert config.owners == []
        assert config.retro == SpecsRetroConfig()
        assert config.change_format is SpecChangeFormat.IN_PLACE
        assert SpecsConfig.SECTION == "specs"

    def test_full_valid_construction(self) -> None:
        config = SpecsConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.owners == [
            TextEntry(key="src/billing", value="F3"),
            TextEntry(key="src/hscaffold/core", value="T07"),
        ]
        assert config.retro == SpecsRetroConfig.model_validate({"folder": "docs/retro", "gate": False})
        assert config.change_format is SpecChangeFormat.DELTA

    @pytest.mark.parametrize("key", ["owners", "retro", "change-format"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert SpecsConfig.model_validate({key: None}) == SpecsConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("owners", "src: F1", SESpecsConfigInvalidOwners),
            ("owners", ["src"], SESpecsConfigInvalidOwners),
            ("owners", 5, SESpecsConfigInvalidOwners),
            ("owners", {"": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"   ": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"/src": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"../src": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"src/../lib": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"C:/src": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"C:src": "F1"}, SESpecsConfigInvalidOwners),
            ("owners", {"src": "F0"}, SESpecsConfigInvalidOwners),
            ("owners", {"src": "T1"}, SESpecsConfigInvalidOwners),
            ("owners", {"src": "X3"}, SESpecsConfigInvalidOwners),
            ("owners", {"src": 3}, SESpecsConfigInvalidOwners),
            ("owners", {"src": ""}, SESpecsConfigInvalidOwners),
            ("owners", {"src": None}, SESpecsConfigInvalidOwners),
            ("owners", {"src/billing": "F1", "src/billing/": "F2"}, SESpecsConfigInvalidOwners),
            ("owners", [{"key": "src", "value": "F1"}, {"key": "src", "value": "F2"}], SESpecsConfigInvalidOwners),
            ("owners", [{"key": "src", "value": "F1"}, {"key": "src/", "value": "F2"}], SESpecsConfigInvalidOwners),
            ("owners", [{"key": "/src", "value": "F1"}], SESpecsConfigInvalidOwners),
            ("owners", [{"key": "src", "value": "X3"}], SESpecsConfigInvalidOwners),
            ("change-format", "patch", SESpecsConfigInvalidChangeFormat),
            ("change-format", "", SESpecsConfigInvalidChangeFormat),
            ("change-format", "   ", SESpecsConfigInvalidChangeFormat),
            ("change-format", "Delta", SESpecsConfigInvalidChangeFormat),
            ("change-format", "in_place", SESpecsConfigInvalidChangeFormat),
            ("change-format", 5, SESpecsConfigInvalidChangeFormat),
            ("change-format", True, SESpecsConfigInvalidChangeFormat),
            ("change-format", ["delta"], SESpecsConfigInvalidChangeFormat),
            ("retro", "docs/retro", SESpecsConfigInvalidRetro),
            ("retro", ["docs/retro"], SESpecsConfigInvalidRetro),
            ("retro", 5, SESpecsConfigInvalidRetro),
            ("retro", True, SESpecsConfigInvalidRetro),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidSpecsConfigException]
    ) -> None:
        with pytest.raises(error_type):
            SpecsConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["owner", "colour", "Retro", "change_format"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            SpecsConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = SpecsConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"owners", "retro", "change-format"}
        assert dumped["change-format"] == "delta"
        assert dumped["owners"] == {"src/billing": "F3", "src/hscaffold/core": "T07"}
        assert SpecsConfig.model_validate(dumped) == config
        assert SpecsConfig.model_validate(config) == config

    def test_the_owners_of_harness_yaml_are_read_and_written_back_exactly(self) -> None:
        section = yaml.safe_load(self.FULL_YAML)

        dumped = SpecsConfig.model_validate(section).model_dump(mode="json", by_alias=True, exclude_unset=True)

        assert yaml.safe_dump(dumped["owners"], sort_keys=False) == yaml.safe_dump(section["owners"], sort_keys=False)

    def test_entries_and_their_mappings_are_accepted_as_the_owners(self) -> None:
        config = SpecsConfig.model_validate(
            {"owners": [TextEntry(key="src/billing", value="F3"), {"key": "src/core", "value": "T07"}]}
        )

        assert config.model_dump(mode="json", by_alias=True)["owners"] == {"src/billing": "F3", "src/core": "T07"}

    @pytest.mark.parametrize(("folder", "expected"), [("src\\billing", "src/billing"), ("src/billing/", "src/billing")])
    def test_a_folder_is_normalised(self, folder: str, expected: str) -> None:
        config = SpecsConfig.model_validate({"owners": {folder: "F2"}})

        assert config.owners == [TextEntry(key=expected, value="F2")]

    @pytest.mark.parametrize("owner", ["F1", "F12", "T01", "T99"])
    def test_a_feature_or_technical_owner_is_accepted(self, owner: str) -> None:
        owners: Dict[str, str] = {"src": owner}

        assert SpecsConfig.model_validate({"owners": owners}).owners == [TextEntry(key="src", value=owner)]

    def test_the_owner_pattern_is_a_class_constant(self) -> None:
        assert SpecsConfig.OWNER_PATTERN.pattern == r"^(F[1-9][0-9]*|T[0-9]{2})$"

    def test_a_retro_object_is_kept(self) -> None:
        retro = SpecsRetroConfig(gate=False)

        assert SpecsConfig.model_validate({"retro": retro}).retro == retro

    def test_a_refused_value_is_an_invalid_model_exception(self) -> None:
        with pytest.raises(SEInvalidModelException):
            SpecsConfig.model_validate({"owners": "x"})

    @pytest.mark.parametrize(
        ("text", "expected"), [("delta", SpecChangeFormat.DELTA), ("  in-place ", SpecChangeFormat.IN_PLACE)]
    )
    def test_a_change_format_is_stripped_and_read_by_its_value(self, text: str, expected: SpecChangeFormat) -> None:
        assert SpecsConfig.model_validate({"change-format": text}).change_format is expected

    def test_a_change_format_member_is_kept(self) -> None:
        config = SpecsConfig.model_validate({"change-format": SpecChangeFormat.DELTA})

        assert config.change_format is SpecChangeFormat.DELTA
