from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.models.language_packs.enums import CostClass
from hscaffold.models.language_packs.toolchain_commands.exceptions import (
    SEToolchainCommandInvalidArguments,
    SEToolchainCommandInvalidCostClass,
    SEToolchainCommandInvalidName,
    SEToolchainCommandInvalidWorkingFolder,
)
from hscaffold.models.language_packs.toolchain_commands.toolchain_command import ToolchainCommand


class TestToolchainCommand:
    def test_defaults(self) -> None:
        command = ToolchainCommand(name="lint", arguments=["fake-tool", "check"])

        assert command.name == "lint"
        assert command.arguments == ["fake-tool", "check"]
        assert command.working_folder == "."
        assert command.cost_class == CostClass.LIGHT

    def test_full_valid_construction(self) -> None:
        command = ToolchainCommand.model_validate(
            {
                "name": "  test  ",
                "arguments": (" fake-tool ", " run ", "--all"),
                "working_folder": " sub/app ",
                "cost_class": "heavy",
            }
        )

        assert command.name == "test"
        assert command.arguments == ["fake-tool", "run", "--all"]
        assert command.working_folder == "sub/app"
        assert command.cost_class == CostClass.HEAVY

    def test_none_becomes_the_default(self) -> None:
        command = ToolchainCommand.model_validate(
            {"name": "lint", "arguments": ["fake-tool"], "working_folder": None, "cost_class": None}
        )

        assert command.working_folder == "."
        assert command.cost_class == CostClass.LIGHT

    def test_a_cost_class_member_is_accepted(self) -> None:
        command = ToolchainCommand(name="e2e", arguments=["fake-tool"], cost_class=CostClass.HEAVY)

        assert command.cost_class == CostClass.HEAVY

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEToolchainCommandInvalidName),
            ("name", "   ", SEToolchainCommandInvalidName),
            ("name", 5, SEToolchainCommandInvalidName),
            ("name", True, SEToolchainCommandInvalidName),
            ("name", None, SEToolchainCommandInvalidName),
            ("arguments", [], SEToolchainCommandInvalidArguments),
            ("arguments", "fake-tool check", SEToolchainCommandInvalidArguments),
            ("arguments", ["fake-tool", ""], SEToolchainCommandInvalidArguments),
            ("arguments", ["fake-tool", "  "], SEToolchainCommandInvalidArguments),
            ("arguments", ["fake-tool", 5], SEToolchainCommandInvalidArguments),
            ("arguments", ["fake-tool", True], SEToolchainCommandInvalidArguments),
            ("arguments", 5, SEToolchainCommandInvalidArguments),
            ("arguments", None, SEToolchainCommandInvalidArguments),
            ("working_folder", "", SEToolchainCommandInvalidWorkingFolder),
            ("working_folder", "/absolute", SEToolchainCommandInvalidWorkingFolder),
            ("working_folder", "../outside", SEToolchainCommandInvalidWorkingFolder),
            ("working_folder", 5, SEToolchainCommandInvalidWorkingFolder),
            ("working_folder", True, SEToolchainCommandInvalidWorkingFolder),
            ("cost_class", "enormous", SEToolchainCommandInvalidCostClass),
            ("cost_class", "", SEToolchainCommandInvalidCostClass),
            ("cost_class", 5, SEToolchainCommandInvalidCostClass),
            ("cost_class", True, SEToolchainCommandInvalidCostClass),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "lint", "arguments": ["fake-tool"]}
        data[field] = value

        with pytest.raises(exception):
            ToolchainCommand.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ToolchainCommand.model_validate({"name": "lint", "arguments": ["fake-tool"], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        command = ToolchainCommand(name="lint", arguments=["fake-tool"])

        with pytest.raises(ValidationError):
            command.name = "test"

    def test_round_trip(self) -> None:
        command = ToolchainCommand(
            name="test", arguments=["fake-tool", "run"], working_folder="sub", cost_class=CostClass.HEAVY
        )

        assert ToolchainCommand.model_validate(command.model_dump()) == command
        assert ToolchainCommand.model_validate_json(command.model_dump_json()) == command
