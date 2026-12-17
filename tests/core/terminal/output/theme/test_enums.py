from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole


class TestEnums:
    LINE_KINDS = {
        "DONE": "done",
        "FAILED": "failed",
        "INFORMATION": "information",
        "NEXT_STEP": "next-step",
        "REFUSED": "refused",
        "RUNNING": "running",
        "SKIPPED": "skipped",
        "WAITING": "waiting",
        "WARNING": "warning",
    }
    THEME_ROLES = {
        "ACCENT": "accent",
        "ERROR": "error",
        "INFORMATION": "information",
        "MUTED": "muted",
        "RUNNING": "running",
        "SUCCESS": "success",
        "WARNING": "warning",
    }

    def test_line_kind_has_exactly_its_pinned_members_and_values(self) -> None:
        assert {member.name: member.value for member in LineKind} == self.LINE_KINDS

    def test_theme_role_has_exactly_its_pinned_members_and_values(self) -> None:
        assert {member.name: member.value for member in ThemeRole} == self.THEME_ROLES

    @pytest.mark.parametrize("enum", [LineKind, ThemeRole])
    def test_every_value_is_kebab_case(self, enum: Type[Enum]) -> None:
        for member in enum:
            assert "_" not in str(member.value)

    @pytest.mark.parametrize("enum", [LineKind, ThemeRole])
    def test_no_two_members_share_a_value_as_unique_requires(self, enum: Type[Enum]) -> None:
        values = [member.value for member in enum]
        assert len(values) == len(set(values))
        assert len(enum.__members__) == len(values)

    @pytest.mark.parametrize("enum", [LineKind, ThemeRole])
    def test_a_member_is_a_string_built_from_its_value(self, enum: Type[Enum]) -> None:
        for member in enum:
            assert isinstance(member, str)
            assert enum(member.value) is member
