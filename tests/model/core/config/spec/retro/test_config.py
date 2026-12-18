from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.spec.retro.config import SpecsRetroConfig
from hscaffold.model.core.config.spec.retro.exception import (
    SEInvalidSpecsRetroConfigException,
    SESpecsRetroConfigInvalidFolder,
    SESpecsRetroConfigInvalidGate,
)


class TestSpecsRetroConfig:
    FULL_YAML = """
folder: docs/retro
gate: false
"""

    def test_defaults(self) -> None:
        config = SpecsRetroConfig.model_validate({})

        assert config.folder == "docs/harness/retro-specs"
        assert config.gate is True
        assert SpecsRetroConfig.SECTION == "specs.retro"

    def test_full_valid_construction(self) -> None:
        config = SpecsRetroConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.folder == "docs/retro"
        assert config.gate is False

    @pytest.mark.parametrize("key", ["folder", "gate"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert SpecsRetroConfig.model_validate({key: None}) == SpecsRetroConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("folder", "", SESpecsRetroConfigInvalidFolder),
            ("folder", "   ", SESpecsRetroConfigInvalidFolder),
            ("folder", "/abs/retro", SESpecsRetroConfigInvalidFolder),
            ("folder", "../retro", SESpecsRetroConfigInvalidFolder),
            ("folder", "a/../retro", SESpecsRetroConfigInvalidFolder),
            ("folder", 5, SESpecsRetroConfigInvalidFolder),
            ("folder", ["a"], SESpecsRetroConfigInvalidFolder),
            ("gate", "yes", SESpecsRetroConfigInvalidGate),
            ("gate", "true", SESpecsRetroConfigInvalidGate),
            ("gate", 1, SESpecsRetroConfigInvalidGate),
            ("gate", 0, SESpecsRetroConfigInvalidGate),
            ("gate", ["true"], SESpecsRetroConfigInvalidGate),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidSpecsRetroConfigException]
    ) -> None:
        with pytest.raises(error_type):
            SpecsRetroConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["gates", "colour", "Folder"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            SpecsRetroConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = SpecsRetroConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"folder", "gate"}
        assert SpecsRetroConfig.model_validate(dumped) == config
        assert SpecsRetroConfig.model_validate(config) == config

    def test_a_refused_value_is_an_invalid_model_exception(self) -> None:
        with pytest.raises(SEInvalidModelException):
            SpecsRetroConfig.model_validate({"gate": "no"})
