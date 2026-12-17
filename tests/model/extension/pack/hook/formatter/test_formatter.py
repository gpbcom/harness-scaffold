from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.hook.formatter.exception import (
    SEHookFormatterInvalidCommand,
    SEHookFormatterInvalidName,
    SEHookFormatterInvalidNeeds,
    SEHookFormatterInvalidPattern,
    SEInvalidHookFormatterException,
)
from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter


class TestHookFormatter:
    def test_defaults(self) -> None:
        formatter = HookFormatter(name="ruff", pattern=r"\.py$", command=["ruff", "format", "{file}"])

        assert formatter.name == "ruff"
        assert formatter.pattern == r"\.py$"
        assert formatter.command == ["ruff", "format", "{file}"]
        assert formatter.needs == []

    def test_full_valid_construction(self) -> None:
        formatter = HookFormatter.model_validate(
            {
                "name": "  prettier  ",
                "pattern": r"  \.(ts|vue)$  ",
                "command": ("prettier", "--write", "{file}"),
                "needs": ["package.json", " config/.prettierrc "],
            }
        )

        assert formatter.name == "prettier"
        assert formatter.pattern == r"\.(ts|vue)$"
        assert formatter.command == ["prettier", "--write", "{file}"]
        assert formatter.needs == ["package.json", "config/.prettierrc"]

    def test_none_becomes_the_default(self) -> None:
        formatter = HookFormatter.model_validate(
            {"name": "ruff", "pattern": "py", "command": ["ruff", "{file}"], "needs": None}
        )

        assert formatter.needs == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEHookFormatterInvalidName),
            ("name", "   ", SEHookFormatterInvalidName),
            ("name", 5, SEHookFormatterInvalidName),
            ("name", True, SEHookFormatterInvalidName),
            ("name", None, SEHookFormatterInvalidName),
            ("pattern", "", SEHookFormatterInvalidPattern),
            ("pattern", "   ", SEHookFormatterInvalidPattern),
            ("pattern", "(unclosed", SEHookFormatterInvalidPattern),
            ("pattern", 5, SEHookFormatterInvalidPattern),
            ("pattern", None, SEHookFormatterInvalidPattern),
            ("command", [], SEHookFormatterInvalidCommand),
            ("command", "ruff {file}", SEHookFormatterInvalidCommand),
            ("command", ["ruff", ""], SEHookFormatterInvalidCommand),
            ("command", ["ruff", 5], SEHookFormatterInvalidCommand),
            ("command", ["ruff", "format"], SEHookFormatterInvalidCommand),
            ("command", ["ruff", "{files}"], SEHookFormatterInvalidCommand),
            ("command", 5, SEHookFormatterInvalidCommand),
            ("command", None, SEHookFormatterInvalidCommand),
            ("needs", "package.json", SEHookFormatterInvalidNeeds),
            ("needs", ["/etc/config"], SEHookFormatterInvalidNeeds),
            ("needs", ["../outside"], SEHookFormatterInvalidNeeds),
            ("needs", ["a/../b"], SEHookFormatterInvalidNeeds),
            ("needs", ["a\\b"], SEHookFormatterInvalidNeeds),
            ("needs", [5], SEHookFormatterInvalidNeeds),
            ("needs", [True], SEHookFormatterInvalidNeeds),
            ("needs", 5, SEHookFormatterInvalidNeeds),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "ruff", "pattern": "py", "command": ["ruff", "{file}"]}
        data[field] = value

        with pytest.raises(exception):
            HookFormatter.model_validate(data)

    def test_every_field_error_is_an_invalid_hook_formatter_exception(self) -> None:
        with pytest.raises(SEInvalidHookFormatterException) as caught:
            HookFormatter.model_validate({"name": "", "pattern": "py", "command": ["ruff", "{file}"]})

        assert isinstance(caught.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookFormatter.model_validate(
                {"name": "ruff", "pattern": "py", "command": ["ruff", "{file}"], "colour": "red"}
            )

    def test_the_model_is_frozen(self) -> None:
        formatter = HookFormatter(name="ruff", pattern="py", command=["ruff", "{file}"])

        with pytest.raises(ValidationError):
            formatter.name = "other"

    def test_round_trip(self) -> None:
        formatter = HookFormatter(name="ruff", pattern="py", command=["ruff", "{file}"], needs=["pyproject.toml"])

        assert HookFormatter.model_validate(formatter.model_dump()) == formatter
        assert HookFormatter.model_validate_json(formatter.model_dump_json()) == formatter
