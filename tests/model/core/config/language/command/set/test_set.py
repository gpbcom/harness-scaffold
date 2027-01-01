from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.set.exception import (
    SEInvalidLanguageCommandSetException,
    SELanguageCommandSetInvalidCommand,
)
from hscaffold.model.core.config.language.command.set.set import LanguageCommandSet
from hscaffold.model.core.config.language.enums import LanguageCommand


class TestLanguageCommandSet:
    NAMES = ("install", "format", "lint", "typecheck", "test")

    def test_defaults(self) -> None:
        commands = LanguageCommandSet()

        assert all(getattr(commands, name) is None for name in self.NAMES)
        assert commands.model_dump() == {}

    def test_full_valid_construction(self) -> None:
        commands = LanguageCommandSet.model_validate(
            {
                "install": {"command": "uv sync"},
                "format": LanguageCommandConfig(command="ruff format"),
                "lint": {"command": "ruff check", "working-folder": "src"},
                "typecheck": {"command": "mypy src"},
                "test": {"command": "pytest"},
            }
        )

        assert commands.install == LanguageCommandConfig(command="uv sync")
        assert commands.format == LanguageCommandConfig(command="ruff format")
        assert commands.lint == LanguageCommandConfig(command="ruff check", working_folder="src")
        assert commands.typecheck == LanguageCommandConfig(command="mypy src")
        assert commands.test == LanguageCommandConfig(command="pytest")

    @pytest.mark.parametrize("name", NAMES)
    def test_none_becomes_the_default(self, name: str) -> None:
        assert LanguageCommandSet.model_validate({name: None}) == LanguageCommandSet()

    @pytest.mark.parametrize("name", NAMES)
    @pytest.mark.parametrize("value", ["go vet", 5, True, ["go vet"]])
    def test_rejects_bad_values(self, name: str, value: JsonValue) -> None:
        with pytest.raises(SELanguageCommandSetInvalidCommand):
            LanguageCommandSet.model_validate({name: value})

    @pytest.mark.parametrize("name", ["build", "Lint", "deploy"])
    def test_rejects_unknown_keys(self, name: str) -> None:
        with pytest.raises(ValidationError):
            LanguageCommandSet.model_validate({name: {"command": "go vet"}})

    def test_round_trip(self) -> None:
        commands = LanguageCommandSet.model_validate(
            {"test": {"command": "go test"}, "lint": {"command": "go vet", "working-folder": "src"}}
        )

        dumped = commands.model_dump(mode="json", by_alias=True)

        assert dumped == {
            "lint": {"command": "go vet", "working-folder": "src"},
            "test": {"command": "go test", "working-folder": "."},
        }
        assert list(dumped) == ["lint", "test"]
        assert LanguageCommandSet.model_validate(dumped) == commands
        assert LanguageCommandSet.model_validate(commands) == commands

    @pytest.mark.parametrize("command", list(LanguageCommand))
    def test_the_command_of_each_member_is_the_one_set_under_its_name(self, command: LanguageCommand) -> None:
        commands = LanguageCommandSet.model_validate({command.value: {"command": f"run {command.value}"}})

        assert commands.command_for(command) == LanguageCommandConfig(command=f"run {command.value}")

    @pytest.mark.parametrize("command", list(LanguageCommand))
    def test_a_member_that_is_not_set_has_no_command(self, command: LanguageCommand) -> None:
        assert LanguageCommandSet().command_for(command) is None

    def test_the_set_is_frozen(self) -> None:
        commands = LanguageCommandSet()
        data: Dict[str, JsonValue] = {"command": "go vet"}

        with pytest.raises(ValidationError):
            commands.lint = LanguageCommandConfig.model_validate(data)

    @pytest.mark.parametrize("error", [SEInvalidLanguageCommandSetException, SELanguageCommandSetInvalidCommand])
    def test_every_exception_is_an_invalid_model_exception(self, error: Type[SEInvalidModelException]) -> None:
        assert issubclass(error, SEInvalidLanguageCommandSetException)
        assert issubclass(error, SEInvalidModelException)
