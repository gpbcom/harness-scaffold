from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.registry.source.hook.enums import PackHookEvent, PackHookShape


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "values"),
        [
            (PackHookEvent, ["after-edit", "agent-end", "before-tool", "session-start"]),
            (PackHookShape, ["flat", "nested"]),
        ],
    )
    def test_a_hook_enum_holds_its_values_sorted_by_name(
        self, enum: Type[Union[PackHookEvent, PackHookShape]], values: List[str]
    ) -> None:
        assert [member.value for member in enum] == values
        assert [member.name for member in enum] == sorted(member.name for member in enum)

    @pytest.mark.parametrize("enum", [PackHookEvent, PackHookShape])
    def test_an_unknown_value_is_refused(self, enum: Type[Union[PackHookEvent, PackHookShape]]) -> None:
        with pytest.raises(ValueError, match="before-commit"):
            enum("before-commit")
