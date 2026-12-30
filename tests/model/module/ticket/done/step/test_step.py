from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.step.exception import (
    SEDoneStepInvalidCommand,
    SEDoneStepInvalidFolder,
    SEDoneStepInvalidPack,
    SEInvalidDoneStepException,
)
from hscaffold.model.module.ticket.done.step.step import DoneStep


def command_data(
    working_folder: str = ".",
    cost_class: str = "light",
) -> Dict[str, JsonValue]:
    return {
        "name": "lint",
        "arguments": ["ruff", "check"],
        "working_folder": working_folder,
        "cost_class": cost_class,
    }


def valid_data() -> Dict[str, JsonValue]:
    return {"pack": "python", "command": command_data()}


class TestDoneStep:
    def test_defaults(self) -> None:
        step = DoneStep.model_validate(valid_data())

        assert step.folder == "."
        assert DoneStep.model_fields["pack"].is_required()
        assert DoneStep.model_fields["command"].is_required()

    def test_full_valid_construction(self) -> None:
        command = ToolchainCommand(name="test", arguments=["pnpm", "test"], working_folder="apps/web")

        step = DoneStep.model_validate({"pack": " typescript ", "command": command, "folder": "frontend"})

        assert step.pack == "typescript"
        assert step.command == command
        assert step.folder == "frontend"

    def test_a_mapping_becomes_a_toolchain_command(self) -> None:
        step = DoneStep.model_validate(valid_data())

        assert isinstance(step.command, ToolchainCommand)
        assert step.command.arguments == ["ruff", "check"]

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["folder"] = None

        assert DoneStep.model_validate(data).folder == "."

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack", "", SEDoneStepInvalidPack),
            ("pack", "  ", SEDoneStepInvalidPack),
            ("pack", None, SEDoneStepInvalidPack),
            ("pack", 5, SEDoneStepInvalidPack),
            ("command", None, SEDoneStepInvalidCommand),
            ("command", "lint", SEDoneStepInvalidCommand),
            ("command", 5, SEDoneStepInvalidCommand),
            ("folder", "/abs", SEDoneStepInvalidFolder),
            ("folder", "../up", SEDoneStepInvalidFolder),
            ("folder", 5, SEDoneStepInvalidFolder),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            DoneStep.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            DoneStep.model_validate(data)

    def test_round_trip(self) -> None:
        step = DoneStep.model_validate({**valid_data(), "folder": "backend"})

        assert DoneStep.model_validate(step.model_dump()) == step
        assert DoneStep.model_validate_json(step.model_dump_json()) == step

    @pytest.mark.parametrize("exception", [SEDoneStepInvalidCommand, SEDoneStepInvalidFolder, SEDoneStepInvalidPack])
    def test_every_field_exception_is_an_invalid_done_step_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidDoneStepException)

    def test_the_model_is_frozen(self) -> None:
        step = DoneStep.model_validate(valid_data())

        with pytest.raises(ValidationError):
            step.folder = "other"

    @pytest.mark.parametrize(
        ("working_folder", "name"),
        [(".", "python-lint"), ("apps/web", "python-lint-apps-web")],
    )
    def test_the_name_joins_the_pack_the_command_and_the_working_folder(self, working_folder: str, name: str) -> None:
        step = DoneStep.model_validate({"pack": "python", "command": command_data(working_folder)})

        assert step.name == name

    def test_the_name_of_a_typescript_lint_in_apps_web(self) -> None:
        step = DoneStep.model_validate({"pack": "typescript", "command": command_data("apps/web")})

        assert step.name == "typescript-lint-apps-web"

    @pytest.mark.parametrize(
        ("cost_class", "heavy"),
        [(CostClass.HEAVY, True), (CostClass.LIGHT, False)],
    )
    def test_heavy_follows_the_cost_class_of_the_command(self, cost_class: CostClass, heavy: bool) -> None:
        step = DoneStep.model_validate({"pack": "python", "command": command_data(cost_class=cost_class.value)})

        assert step.heavy is heavy

    @pytest.mark.parametrize(
        ("name", "end_to_end"),
        [("e2e", True), ("lint", False), ("test", False), ("e2e-smoke", False)],
    )
    def test_end_to_end_is_true_only_for_a_command_named_e2e(self, name: str, end_to_end: bool) -> None:
        step = DoneStep.model_validate({"pack": "python", "command": {**command_data(), "name": name}})

        assert DoneStep.END_TO_END_NAME == "e2e"
        assert step.end_to_end is end_to_end

    def test_the_location_joins_the_tree_the_folder_and_the_working_folder(self) -> None:
        tree = Path("/tmp/my tree/work space")
        step = DoneStep.model_validate({"pack": "python", "command": command_data("apps/web"), "folder": "frontend"})

        assert step.location(tree) == tree / "frontend" / "apps/web"

    def test_the_location_of_the_root_folders_is_the_tree_itself(self) -> None:
        tree = Path("/tmp/my tree")
        step = DoneStep.model_validate(valid_data())

        assert step.location(tree) == tree
