from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.check.exception import (
    SEHookCheckInvalidCommand,
    SEHookCheckInvalidCostClass,
    SEHookCheckInvalidName,
    SEHookCheckInvalidNeeds,
    SEHookCheckInvalidPattern,
)


class TestHookCheck:
    def test_defaults(self) -> None:
        check = HookCheck(name="ruff", pattern=r"\.py$", command=["ruff", "check", "{files}"])

        assert check.name == "ruff"
        assert check.pattern == r"\.py$"
        assert check.command == ["ruff", "check", "{files}"]
        assert check.needs == []
        assert check.cost_class == CostClass.LIGHT

    def test_full_valid_construction(self) -> None:
        check = HookCheck.model_validate(
            {
                "name": "  mypy  ",
                "pattern": r"\.py$",
                "command": ("mypy", "{files}"),
                "needs": ["pyproject.toml"],
                "cost_class": "heavy",
            }
        )

        assert check.name == "mypy"
        assert check.command == ["mypy", "{files}"]
        assert check.needs == ["pyproject.toml"]
        assert check.cost_class == CostClass.HEAVY

    def test_the_keys_are_kebab_case_and_the_snake_case_names_are_accepted(self) -> None:
        check = HookCheck.model_validate({"name": "a", "pattern": "py", "command": ["a"], "cost-class": "heavy"})

        assert check.cost_class == CostClass.HEAVY
        assert check.model_dump(by_alias=True)["cost-class"] == CostClass.HEAVY

    def test_a_cost_class_member_is_accepted(self) -> None:
        check = HookCheck(name="a", pattern="py", command=["a"], cost_class=CostClass.HEAVY)

        assert check.cost_class == CostClass.HEAVY

    def test_a_command_without_the_files_item_is_accepted(self) -> None:
        assert HookCheck(name="a", pattern="py", command=["a", "--all"]).command == ["a", "--all"]

    @pytest.mark.parametrize("key", ["needs", "cost_class"])
    def test_none_becomes_the_default(self, key: str) -> None:
        data: Dict[str, JsonValue] = {"name": "a", "pattern": "py", "command": ["a"], key: None}

        assert HookCheck.model_validate(data) == HookCheck(name="a", pattern="py", command=["a"])

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEHookCheckInvalidName),
            ("name", "   ", SEHookCheckInvalidName),
            ("name", 5, SEHookCheckInvalidName),
            ("name", None, SEHookCheckInvalidName),
            ("pattern", "", SEHookCheckInvalidPattern),
            ("pattern", "(unclosed", SEHookCheckInvalidPattern),
            ("pattern", 5, SEHookCheckInvalidPattern),
            ("pattern", None, SEHookCheckInvalidPattern),
            ("command", [], SEHookCheckInvalidCommand),
            ("command", "ruff check", SEHookCheckInvalidCommand),
            ("command", ["ruff", ""], SEHookCheckInvalidCommand),
            ("command", ["ruff", 5], SEHookCheckInvalidCommand),
            ("command", 5, SEHookCheckInvalidCommand),
            ("command", None, SEHookCheckInvalidCommand),
            ("needs", "package.json", SEHookCheckInvalidNeeds),
            ("needs", ["/etc/config"], SEHookCheckInvalidNeeds),
            ("needs", ["../outside"], SEHookCheckInvalidNeeds),
            ("needs", ["a\\b"], SEHookCheckInvalidNeeds),
            ("needs", [5], SEHookCheckInvalidNeeds),
            ("cost_class", "enormous", SEHookCheckInvalidCostClass),
            ("cost_class", "", SEHookCheckInvalidCostClass),
            ("cost_class", 5, SEHookCheckInvalidCostClass),
            ("cost_class", True, SEHookCheckInvalidCostClass),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "a", "pattern": "py", "command": ["a", "{files}"]}
        data[field] = value

        with pytest.raises(exception):
            HookCheck.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookCheck.model_validate({"name": "a", "pattern": "py", "command": ["a"], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        check = HookCheck(name="a", pattern="py", command=["a"])

        with pytest.raises(ValidationError):
            check.name = "b"

    def test_round_trip(self) -> None:
        check = HookCheck(
            name="a", pattern="py", command=["a", "{files}"], needs=["x.toml"], cost_class=CostClass.HEAVY
        )

        assert HookCheck.model_validate(check.model_dump(by_alias=True)) == check
        assert HookCheck.model_validate_json(check.model_dump_json()) == check
