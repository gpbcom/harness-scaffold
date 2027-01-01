from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.extension.registry.source.enums import PackKind


class TestEnums:
    @pytest.mark.parametrize(
        ("name", "value"),
        [
            ("AGENT", "agent"),
            ("CATALOGUE", "catalogue"),
            ("HOOK", "hook"),
            ("LANGUAGE", "language"),
            ("MCP_SERVER", "mcp-server"),
            ("RULE", "rule"),
            ("SKILL", "skill"),
            ("WORKFLOW", "workflow"),
        ],
    )
    def test_a_pack_kind_has_its_kebab_case_value(self, name: str, value: str) -> None:
        member: PackKind = PackKind[name]

        assert member.value == value
        assert "_" not in member.value
        assert PackKind(value) is member

    def test_the_company_pack_kind_is_company(self) -> None:
        assert PackKind.COMPANY.value == "company"
        assert PackKind("company") is PackKind.COMPANY

    def test_a_pack_kind_has_nine_unique_members(self) -> None:
        values: List[str] = [kind.value for kind in PackKind]

        assert len(values) == 9
        assert len(set(values)) == 9

    def test_the_pack_kinds_are_sorted_by_name(self) -> None:
        names: List[str] = [kind.name for kind in PackKind]

        assert names == [
            "AGENT",
            "CATALOGUE",
            "COMPANY",
            "HOOK",
            "LANGUAGE",
            "MCP_SERVER",
            "RULE",
            "SKILL",
            "WORKFLOW",
        ]

    def test_an_unknown_pack_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="adapter"):
            PackKind("adapter")

    def test_the_registry_kind_has_its_five_members(self) -> None:
        values: List[str] = [kind.value for kind in RegistryKind]

        assert values == ["language-pack", "git-host", "pm-tool", "ai-tool", "capture"]
