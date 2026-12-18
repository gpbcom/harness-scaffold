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
from hscaffold.model.core.config.spec.exception import (
    SEInvalidSpecsConfigException,
    SESpecsConfigInvalidOwners,
    SESpecsConfigInvalidRetro,
)
from hscaffold.model.core.config.spec.retro.config import SpecsRetroConfig


class TestSpecsConfig:
    FULL_YAML = """
owners:
  src/billing: F3
  src/hscaffold/core: T07
retro:
  folder: docs/retro
  gate: false
"""

    def test_defaults(self) -> None:
        config = SpecsConfig.model_validate({})

        assert config.owners == {}
        assert config.retro == SpecsRetroConfig()
        assert SpecsConfig.SECTION == "specs"

    def test_full_valid_construction(self) -> None:
        config = SpecsConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.owners == {"src/billing": "F3", "src/hscaffold/core": "T07"}
        assert config.retro == SpecsRetroConfig.model_validate({"folder": "docs/retro", "gate": False})

    @pytest.mark.parametrize("key", ["owners", "retro"])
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

    @pytest.mark.parametrize("key", ["owner", "colour", "Retro"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            SpecsConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = SpecsConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"owners", "retro"}
        assert SpecsConfig.model_validate(dumped) == config
        assert SpecsConfig.model_validate(config) == config

    @pytest.mark.parametrize(("folder", "expected"), [("src\\billing", "src/billing"), ("src/billing/", "src/billing")])
    def test_a_folder_is_normalised(self, folder: str, expected: str) -> None:
        config = SpecsConfig.model_validate({"owners": {folder: "F2"}})

        assert config.owners == {expected: "F2"}

    @pytest.mark.parametrize("owner", ["F1", "F12", "T01", "T99"])
    def test_a_feature_or_technical_owner_is_accepted(self, owner: str) -> None:
        owners: Dict[str, str] = {"src": owner}

        assert SpecsConfig.model_validate({"owners": owners}).owners == owners

    def test_the_owner_pattern_is_a_class_constant(self) -> None:
        assert SpecsConfig.OWNER_PATTERN.pattern == r"^(F[1-9][0-9]*|T[0-9]{2})$"

    def test_a_retro_object_is_kept(self) -> None:
        retro = SpecsRetroConfig(gate=False)

        assert SpecsConfig.model_validate({"retro": retro}).retro == retro

    def test_a_refused_value_is_an_invalid_model_exception(self) -> None:
        with pytest.raises(SEInvalidModelException):
            SpecsConfig.model_validate({"owners": "x"})
