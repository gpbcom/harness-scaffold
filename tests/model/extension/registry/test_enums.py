from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.registry.enums import RegistryKind


class TestEnums:
    def test_the_four_members_have_their_values(self) -> None:
        assert RegistryKind.LANGUAGE_PACK.value == "language-pack"
        assert RegistryKind.GIT_HOST.value == "git-host"
        assert RegistryKind.PM_TOOL.value == "pm-tool"
        assert RegistryKind.AI_TOOL.value == "ai-tool"

    def test_the_capture_member_has_its_value(self) -> None:
        assert RegistryKind.CAPTURE.value == "capture"

    def test_the_members_are_listed_in_the_order_of_the_registry(self) -> None:
        expected: List[RegistryKind] = [
            RegistryKind.LANGUAGE_PACK,
            RegistryKind.GIT_HOST,
            RegistryKind.PM_TOOL,
            RegistryKind.AI_TOOL,
            RegistryKind.CAPTURE,
        ]

        assert list(RegistryKind) == expected

    def test_a_member_is_built_from_its_value(self) -> None:
        assert RegistryKind("git-host") is RegistryKind.GIT_HOST

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="storage-engine"):
            RegistryKind("storage-engine")

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values: List[str] = [kind.value for kind in RegistryKind]

        assert len(values) == 5
        assert len(set(values)) == len(values)
        assert len(RegistryKind.__members__) == len(list(RegistryKind))

    @pytest.mark.parametrize(
        ("value", "group"),
        [
            ("language-pack", "hscaffold.language_packs"),
            ("git-host", "hscaffold.git_hosts"),
            ("pm-tool", "hscaffold.pm_tools"),
            ("ai-tool", "hscaffold.ai_tools"),
            ("capture", "hscaffold.captures"),
        ],
    )
    def test_each_kind_has_its_entry_point_group(self, value: str, group: str) -> None:
        assert RegistryKind(value).group == group
