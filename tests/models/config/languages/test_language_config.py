from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.models.config.harness_config.exceptions import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.models.config.languages.exceptions import (
    SEInvalidLanguageConfigException,
    SELanguageConfigInvalidId,
    SELanguageConfigInvalidToolchain,
    SELanguageConfigUnknownToolchain,
)
from hscaffold.models.config.languages.language_config import LanguageConfig


class TestLanguageConfig:
    def test_defaults(self) -> None:
        config = LanguageConfig(id="python")

        assert config.id == "python"
        assert config.toolchain is None
        assert LanguageConfig.SECTION == "languages"

    def test_full_valid_construction(self) -> None:
        config = LanguageConfig(id="  typescript  ", toolchain="  npm  ")

        assert config.id == "typescript"
        assert config.toolchain == "npm"

    def test_none_becomes_the_default(self) -> None:
        assert LanguageConfig(id="python", toolchain=None).toolchain is None

    @pytest.mark.parametrize(
        ("data", "error_type"),
        [
            ({"id": ""}, SELanguageConfigInvalidId),
            ({"id": "   "}, SELanguageConfigInvalidId),
            ({"id": 5}, SELanguageConfigInvalidId),
            ({"id": True}, SELanguageConfigInvalidId),
            ({"id": None}, SELanguageConfigInvalidId),
            ({"id": ["python"]}, SELanguageConfigInvalidId),
            ({"id": "python", "toolchain": ""}, SELanguageConfigInvalidToolchain),
            ({"id": "python", "toolchain": "   "}, SELanguageConfigInvalidToolchain),
            ({"id": "python", "toolchain": 5}, SELanguageConfigInvalidToolchain),
            ({"id": "python", "toolchain": True}, SELanguageConfigInvalidToolchain),
            ({"id": "python", "toolchain": ["npm"]}, SELanguageConfigInvalidToolchain),
        ],
    )
    def test_rejects_bad_values(
        self,
        data: Dict[str, JsonValue],
        error_type: Type[SEInvalidLanguageConfigException],
    ) -> None:
        with pytest.raises(error_type):
            LanguageConfig.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            LanguageConfig.model_validate({"id": "python", "colour": "red"})

        assert "languages.colour" in caught.value.cause
        assert "id, toolchain" in caught.value.action

    def test_a_credential_key_is_refused_without_its_value(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as caught:
            LanguageConfig.model_validate({"id": "python", "token": "s3cret-value"})

        assert "token" in str(caught.value)
        assert "s3cret-value" not in str(caught.value)

    def test_a_missing_id_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            LanguageConfig.model_validate({"toolchain": "npm"})

        assert "languages.id" in caught.value.cause

    def test_a_value_that_is_not_a_mapping_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigInvalidSection):
            LanguageConfig.model_validate(["python"])

    def test_a_bad_value_is_an_invalid_language_config_exception(self) -> None:
        with pytest.raises(SEInvalidLanguageConfigException):
            LanguageConfig(id="")

    def test_round_trip(self) -> None:
        config = LanguageConfig(id="typescript", toolchain="npm")

        assert LanguageConfig.model_validate(config) == config
        assert LanguageConfig.model_validate({"id": "typescript", "toolchain": "npm"}) == config

    def test_an_entry_without_a_toolchain_is_serialised_as_the_bare_id(self) -> None:
        assert LanguageConfig(id="python").model_dump(mode="json") == "python"

    def test_an_entry_with_a_toolchain_is_serialised_as_a_mapping(self) -> None:
        dumped = LanguageConfig(id="typescript", toolchain="npm").model_dump(mode="json")

        assert dumped == {"id": "typescript", "toolchain": "npm"}

    @pytest.mark.parametrize("toolchain", [None, "default", "poetry"])
    def test_a_declared_toolchain_or_none_is_accepted(self, toolchain: str) -> None:
        LanguageConfig(id="python", toolchain=toolchain).check_toolchain(["default", "poetry"])

    def test_an_undeclared_toolchain_names_every_declared_one(self) -> None:
        config = LanguageConfig(id="python", toolchain="maven")

        with pytest.raises(SELanguageConfigUnknownToolchain) as caught:
            config.check_toolchain(["default", "poetry"])

        assert caught.value.cause == "Invalid languages.toolchain: 'maven' for the pack 'python'."
        assert caught.value.action == "Use one of the toolchains of python: default, poetry."

    def test_the_first_declared_toolchain_is_dropped(self) -> None:
        config = LanguageConfig(id="python", toolchain="default")

        assert config.without_default_toolchain(["default", "poetry"]) == LanguageConfig(id="python")

    def test_another_toolchain_is_kept(self) -> None:
        config = LanguageConfig(id="python", toolchain="poetry")

        assert config.without_default_toolchain(["default", "poetry"]) == config

    def test_a_pack_without_toolchains_keeps_its_entry(self) -> None:
        config = LanguageConfig(id="python", toolchain="default")

        assert config.without_default_toolchain([]) == config
