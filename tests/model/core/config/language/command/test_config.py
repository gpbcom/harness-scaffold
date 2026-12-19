from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.exception import (
    SEInvalidLanguageCommandConfigException,
    SELanguageCommandConfigInvalidCommand,
    SELanguageCommandConfigInvalidWorkingFolder,
)


class TestLanguageCommandConfig:
    def test_defaults(self) -> None:
        config = LanguageCommandConfig(command="go vet ./...")

        assert config.command == "go vet ./..."
        assert config.working_folder == "."
        assert LanguageCommandConfig.SECTION == "languages.commands"
        assert LanguageCommandConfig.SHELL_OPERATORS == ("&&", "||", "|", ";", "&", ">", ">>", "<")

    def test_full_valid_construction(self) -> None:
        config = LanguageCommandConfig(command="  go test ./...  ", working_folder="  services/api  ")

        assert config.command == "go test ./..."
        assert config.working_folder == "services/api"

    def test_none_becomes_the_default(self) -> None:
        assert LanguageCommandConfig.model_validate({"command": "go vet", "working_folder": None}).working_folder == "."

    @pytest.mark.parametrize(
        ("data", "error_type"),
        [
            ({"command": ""}, SELanguageCommandConfigInvalidCommand),
            ({"command": "   "}, SELanguageCommandConfigInvalidCommand),
            ({"command": 5}, SELanguageCommandConfigInvalidCommand),
            ({"command": True}, SELanguageCommandConfigInvalidCommand),
            ({"command": None}, SELanguageCommandConfigInvalidCommand),
            ({"command": ["go", "vet"]}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet\ngo test"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet\r\n"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go 'vet"}, SELanguageCommandConfigInvalidCommand),
            ({"command": 'go "vet'}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet && go test"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet || true"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet | tee out"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet ; go test"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet &"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet > out"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet >> out"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet < in"}, SELanguageCommandConfigInvalidCommand),
            ({"command": "go vet", "working-folder": ""}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "   "}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": 5}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": True}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": ["a"]}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "a\\b"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": ".."}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "a/../b"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "../a"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "/etc"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "~"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "~/work"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "C:/work"}, SELanguageCommandConfigInvalidWorkingFolder),
            ({"command": "go vet", "working-folder": "c:work"}, SELanguageCommandConfigInvalidWorkingFolder),
        ],
    )
    def test_rejects_bad_values(
        self,
        data: Dict[str, JsonValue],
        error_type: Type[SEInvalidLanguageCommandConfigException],
    ) -> None:
        with pytest.raises(error_type):
            LanguageCommandConfig.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            LanguageCommandConfig.model_validate({"command": "go vet", "colour": "red"})

        assert "languages.commands.colour" in caught.value.cause
        assert "command, working-folder" in caught.value.action

    def test_a_missing_command_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            LanguageCommandConfig.model_validate({"working-folder": "src"})

        assert "languages.commands.command" in caught.value.cause

    def test_a_bad_value_is_an_invalid_language_command_config_exception(self) -> None:
        with pytest.raises(SEInvalidLanguageCommandConfigException):
            LanguageCommandConfig(command="")

    def test_round_trip(self) -> None:
        config = LanguageCommandConfig(command="go vet ./...", working_folder="services/api")

        assert LanguageCommandConfig.model_validate(config) == config
        assert (
            LanguageCommandConfig.model_validate({"command": "go vet ./...", "working-folder": "services/api"})
            == config
        )
        assert config.model_dump(mode="json") == {"command": "go vet ./...", "working-folder": "services/api"}

    def test_the_arguments_are_the_command_line_split_with_the_quotes_removed(self) -> None:
        config = LanguageCommandConfig(command="go test -run 'Test One' --tags=\"a b\" ./...")

        assert config.arguments == ["go", "test", "-run", "Test One", "--tags=a b", "./..."]

    def test_a_quoted_operator_is_an_argument_and_is_accepted(self) -> None:
        assert LanguageCommandConfig(command="grep '&&' file").arguments == ["grep", "&&", "file"]

    def test_a_refusal_of_the_command_never_quotes_the_value(self) -> None:
        with pytest.raises(SELanguageCommandConfigInvalidCommand) as caught:
            LanguageCommandConfig.model_validate({"command": "deploy --password=s3cret-value && rm"})

        assert "s3cret-value" not in str(caught.value)
        assert "s3cret-value" not in caught.value.cause
        assert "s3cret-value" not in caught.value.action

    def test_an_unclosed_quote_refusal_never_quotes_the_value(self) -> None:
        with pytest.raises(SELanguageCommandConfigInvalidCommand) as caught:
            LanguageCommandConfig.model_validate({"command": "deploy 's3cret-value"})

        assert "s3cret-value" not in str(caught.value)
