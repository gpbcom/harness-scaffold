from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.exception import (
    SELanguageCommandConfigInvalidCommand,
    SELanguageCommandConfigInvalidWorkingFolder,
)
from hscaffold.model.core.config.language.command.set.set import LanguageCommandSet
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.core.config.language.exception import SELanguageConfigInvalidCommands


class TestLanguageCommands:
    BASE = (
        "project:\n"
        "  name: acme-api\n"
        "  description: Billing API for Acme\n"
        "languages:\n"
        "- id: go\n"
        "  commands:\n"
        "    lint:\n"
        "      command: go vet ./...\n"
        "      working-folder: .\n"
        "    test:\n"
        "      command: go test ./...\n"
        "      working-folder: services/api\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "modules:\n"
        "  tickets: true\n"
        "  specs: true\n"
        "  board: true\n"
        "  rules: true\n"
        "  qa: false\n"
    )

    def test_a_mapping_in_the_files_kebab_case_keys_is_accepted(self) -> None:
        config = LanguageConfig.model_validate(
            {"id": "go", "commands": {"lint": {"command": "go vet ./...", "working-folder": "src"}}}
        )

        assert config.commands == LanguageCommandSet(
            lint=LanguageCommandConfig(command="go vet ./...", working_folder="src")
        )

    def test_an_entry_without_commands_keeps_none(self) -> None:
        assert LanguageConfig(id="go").commands is None
        assert LanguageConfig(id="go", commands=None).commands is None

    def test_a_working_folder_left_out_is_the_current_folder(self) -> None:
        config = LanguageConfig.model_validate({"id": "go", "commands": {"test": {"command": "go test"}}})

        assert config.commands is not None
        command = config.commands.command_for(LanguageCommand.TEST)
        assert command is not None
        assert command.working_folder == "."

    @pytest.mark.parametrize("name", ["install", "format", "lint", "typecheck", "test"])
    def test_each_of_the_five_names_is_accepted(self, name: str) -> None:
        config = LanguageConfig.model_validate({"id": "go", "commands": {name: {"command": "go run"}}})

        assert config.commands == LanguageCommandSet.model_validate({name: {"command": "go run"}})

    @pytest.mark.parametrize(
        "commands",
        [
            {},
            "go vet",
            ["go vet"],
            5,
            True,
            {"build": {"command": "go build"}},
            {"Lint": {"command": "go vet"}},
            {"lint": {"command": "go vet"}, "deploy": {"command": "go push"}},
            {5: {"command": "go vet"}},
        ],
    )
    def test_a_bad_commands_value_is_refused_with_the_five_names(self, commands: JsonValue) -> None:
        with pytest.raises(SELanguageConfigInvalidCommands) as caught:
            LanguageConfig.model_validate({"id": "go", "commands": commands})

        for name in ("install", "format", "lint", "typecheck", "test"):
            assert name in caught.value.action

    def test_an_entrys_own_fault_raises_the_exception_of_the_command(self) -> None:
        with pytest.raises(SELanguageCommandConfigInvalidCommand):
            LanguageConfig.model_validate({"id": "go", "commands": {"lint": {"command": "go vet && go test"}}})

        with pytest.raises(SELanguageCommandConfigInvalidWorkingFolder):
            LanguageConfig.model_validate(
                {"id": "go", "commands": {"lint": {"command": "go vet", "working-folder": "../up"}}}
            )

    def test_an_unknown_key_of_an_entry_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            LanguageConfig.model_validate({"id": "go", "commands": {"lint": {"command": "go vet", "shell": "sh"}}})

    def test_the_commands_key_is_listed_among_the_keys_of_an_entry(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            LanguageConfig.model_validate({"id": "go", "colour": "red"})

        assert "id, toolchain, commands" in caught.value.action

    def test_the_commands_are_serialised_in_the_order_of_the_enum_with_plain_string_keys(self) -> None:
        config = LanguageConfig(
            id="go",
            commands=LanguageCommandSet(
                test=LanguageCommandConfig(command="go test ./..."),
                lint=LanguageCommandConfig(command="go vet ./..."),
            ),
        )

        dumped = config.model_dump(mode="json")

        assert dumped == {
            "id": "go",
            "commands": {
                "lint": {"command": "go vet ./...", "working-folder": "."},
                "test": {"command": "go test ./...", "working-folder": "."},
            },
        }
        assert isinstance(dumped, dict)
        assert list(dumped["commands"]) == ["lint", "test"]
        assert all(type(key) is str for key in dumped["commands"])

    def test_the_toolchain_comes_before_the_commands_when_both_are_set(self) -> None:
        config = LanguageConfig(
            id="go",
            toolchain="modules",
            commands=LanguageCommandSet(lint=LanguageCommandConfig(command="go vet")),
        )

        dumped = config.model_dump(mode="json")

        assert isinstance(dumped, dict)
        assert list(dumped) == ["id", "toolchain", "commands"]

    def test_an_entry_with_neither_key_is_still_the_bare_id(self) -> None:
        assert LanguageConfig(id="python").model_dump(mode="json") == "python"

    def test_an_entry_with_a_toolchain_only_is_still_id_and_toolchain(self) -> None:
        dumped = LanguageConfig(id="typescript", toolchain="npm").model_dump(mode="json")

        assert dumped == {"id": "typescript", "toolchain": "npm"}

    def test_a_round_trip_of_an_entry_with_commands(self) -> None:
        config = LanguageConfig(
            id="go",
            commands=LanguageCommandSet(format=LanguageCommandConfig(command="gofmt -w .", working_folder="src")),
        )

        assert LanguageConfig.model_validate(config.model_dump(mode="json")) == config

    def test_a_whole_configuration_is_read_and_written_back_with_the_same_bytes(self, tmp_path: Path) -> None:
        source = tmp_path / "harness.yaml"
        source.write_bytes(self.BASE.encode("utf-8"))
        file = HarnessConfigFile()

        config = file.load(source)
        target = tmp_path / "copy.yaml"
        file.write(config, target)

        assert target.read_bytes() == self.BASE.encode("utf-8")

    def test_a_loaded_configuration_holds_the_commands_in_its_languages(self, tmp_path: Path) -> None:
        source = tmp_path / "harness.yaml"
        source.write_bytes(self.BASE.encode("utf-8"))

        config = HarnessConfigFile().load(source)

        first, second = config.languages
        assert first.commands is not None
        assert first.commands == LanguageCommandSet(
            lint=LanguageCommandConfig(command="go vet ./..."),
            test=LanguageCommandConfig(command="go test ./...", working_folder="services/api"),
        )
        assert second == LanguageConfig(id="python")

    def test_a_file_without_commands_is_written_as_today(self, tmp_path: Path) -> None:
        text = (
            self.BASE.split("languages:\n")[0]
            + "languages:\n- go\n- id: typescript\n  toolchain: npm\n"
            + "git:\n"
            + self.BASE.split("git:\n")[1]
        )
        source = tmp_path / "harness.yaml"
        source.write_bytes(text.encode("utf-8"))
        file = HarnessConfigFile()

        target = tmp_path / "copy.yaml"
        file.write(file.load(source), target)

        written: Dict[str, List[JsonValue]] = yaml.safe_load(target.read_text(encoding="utf-8"))
        assert written["languages"] == ["go", {"id": "typescript", "toolchain": "npm"}]

    def test_a_bad_command_in_a_file_is_refused_with_the_path(self, tmp_path: Path) -> None:
        source = tmp_path / "harness.yaml"
        source.write_bytes(self.BASE.replace("go vet ./...", "go vet && go test").encode("utf-8"))

        with pytest.raises(SELanguageCommandConfigInvalidCommand) as caught:
            HarnessConfigFile().load(source)

        assert str(source) in caught.value.cause
