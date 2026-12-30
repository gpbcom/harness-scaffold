from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.pipeline.check.enums import CheckTool

PINNED: List[str] = [
    "black",
    "eslint",
    "flake8",
    "isort",
    "jest",
    "mypy",
    "playwright",
    "prettier",
    "pylint",
    "pytest",
    "reuse",
    "ruff",
    "tsc",
    "vitest",
]


class TestEnums:
    def test_the_check_tool_has_its_pinned_values_in_order(self) -> None:
        assert [member.value for member in CheckTool] == PINNED

    @pytest.mark.parametrize("value", PINNED)
    def test_a_member_is_built_from_its_value(self, value: str) -> None:
        assert CheckTool(value) == value

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            CheckTool("no-such-value")

    def test_the_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in CheckTool)
        assert all(member.value == member.name.lower() for member in CheckTool)
