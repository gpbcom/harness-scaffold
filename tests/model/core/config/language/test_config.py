from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.set.set import LanguageCommandSet
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.core.config.language.exception import (
    SEInvalidLanguageConfigException,
    SELanguageConfigInvalidCommands,
    SELanguageConfigInvalidId,
    SELanguageConfigInvalidToolchain,
    SELanguageConfigUnknownToolchain,
)


class TestLanguageConfig:
    def test_defaults(self) -> None:
        config = LanguageConfig(id="python")

        assert config.id == "python"
        assert config.toolchain is None
        assert config.commands is None
        assert LanguageConfig.SECTION == "languages"

    def test_full_valid_construction(self) -> None:
        config = LanguageConfig(id="  typescript  ", toolchain="  npm  ")

        assert config.id == "typescript"
        assert config.toolchain == "npm"

    def test_the_commands_of_a_mapping_become_a_command_set(self) -> None:
        config = LanguageConfig.model_validate({"id": "go", "commands": {"lint": {"command": "go vet"}}})

        assert isinstance(config.commands, LanguageCommandSet)
        assert config.commands.lint == LanguageCommandConfig(command="go vet")
        assert config.commands.test is None

    def test_a_command_set_is_accepted_as_the_commands(self) -> None:
        commands = LanguageCommandSet(test=LanguageCommandConfig(command="go test"))

        assert LanguageConfig.model_validate({"id": "go", "commands": commands}).commands == commands

    def test_none_becomes_the_default(self) -> None:
        assert LanguageConfig(id="python", toolchain=None).toolchain is None
        assert LanguageConfig(id="python", commands=None).commands is None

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
            ({"id": "go", "commands": {}}, SELanguageConfigInvalidCommands),
            ({"id": "go", "commands": "go vet"}, SELanguageConfigInvalidCommands),
            ({"id": "go", "commands": ["go vet"]}, SELanguageConfigInvalidCommands),
            ({"id": "go", "commands": 5}, SELanguageConfigInvalidCommands),
            ({"id": "go", "commands": True}, SELanguageConfigInvalidCommands),
            ({"id": "go", "commands": {"build": {"command": "go build"}}}, SELanguageConfigInvalidCommands),
            ({"id": "go", "commands": {"Lint": {"command": "go vet"}}}, SELanguageConfigInvalidCommands),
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

    @pytest.mark.parametrize(
        "text",
        [
            "id: go\ncommands:\n  lint:\n    command: go vet ./...\n    working-folder: .\n"
            "  test:\n    command: go test ./...\n    working-folder: services/api\n",
            "id: typescript\ntoolchain: npm\ncommands:\n  install:\n    command: npm ci\n    working-folder: web\n",
            "python\n",
        ],
    )
    def test_a_languages_entry_of_harness_yaml_is_read_and_written_back_exactly(self, text: str) -> None:
        section = yaml.safe_load(text)
        data = {"id": section} if isinstance(section, str) else section

        config = LanguageConfig.model_validate(data)
        dumped = config.model_dump(mode="json", by_alias=True)

        assert yaml.safe_dump(dumped, sort_keys=False) == yaml.safe_dump(section, sort_keys=False)
        assert (
            LanguageConfig.model_validate(config.model_dump(mode="json") if isinstance(dumped, dict) else data)
            == config
        )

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
