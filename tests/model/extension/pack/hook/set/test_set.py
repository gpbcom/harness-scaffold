from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter
from hscaffold.model.extension.pack.hook.set.exception import (
    SEHookSetInvalidChecks,
    SEHookSetInvalidFormatters,
    SEHookSetInvalidPack,
)
from hscaffold.model.extension.pack.hook.set.set import HookSet


class TestHookSet:
    FORMATTER: Dict[str, JsonValue] = {"name": "ruff", "pattern": "py", "command": ["ruff", "{file}"]}
    CHECK: Dict[str, JsonValue] = {"name": "mypy", "pattern": "py", "command": ["mypy", "{files}"]}

    def test_defaults(self) -> None:
        hook_set = HookSet(pack="python")

        assert hook_set.pack == "python"
        assert hook_set.formatters == []
        assert hook_set.checks == []

    def test_full_valid_construction(self) -> None:
        hook_set = HookSet.model_validate(
            {"pack": "  python  ", "formatters": [self.FORMATTER], "checks": [self.CHECK]}
        )

        assert hook_set.pack == "python"
        assert hook_set.formatters == [HookFormatter.model_validate(self.FORMATTER)]
        assert hook_set.checks == [HookCheck.model_validate(self.CHECK)]

    @pytest.mark.parametrize("key", ["formatters", "checks"])
    def test_none_becomes_the_default(self, key: str) -> None:
        data: Dict[str, JsonValue] = {"pack": "python", key: None}

        assert HookSet.model_validate(data) == HookSet(pack="python")

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack", "", SEHookSetInvalidPack),
            ("pack", "   ", SEHookSetInvalidPack),
            ("pack", 5, SEHookSetInvalidPack),
            ("pack", True, SEHookSetInvalidPack),
            ("pack", None, SEHookSetInvalidPack),
            ("formatters", "ruff", SEHookSetInvalidFormatters),
            ("formatters", 5, SEHookSetInvalidFormatters),
            ("formatters", {"name": "ruff"}, SEHookSetInvalidFormatters),
            ("checks", "mypy", SEHookSetInvalidChecks),
            ("checks", 5, SEHookSetInvalidChecks),
            ("checks", {"name": "mypy"}, SEHookSetInvalidChecks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"pack": "python"}
        data[field] = value

        with pytest.raises(exception):
            HookSet.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookSet.model_validate({"pack": "python", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        hook_set = HookSet(pack="python")

        with pytest.raises(ValidationError):
            hook_set.pack = "other"

    def test_round_trip(self) -> None:
        hook_set = HookSet.model_validate({"pack": "python", "formatters": [self.FORMATTER], "checks": [self.CHECK]})

        assert HookSet.model_validate(hook_set.model_dump(by_alias=True)) == hook_set
        assert HookSet.model_validate_json(hook_set.model_dump_json()) == hook_set
