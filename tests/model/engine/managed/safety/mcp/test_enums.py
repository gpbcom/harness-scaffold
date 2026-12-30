from __future__ import annotations

from enum import StrEnum
from typing import List, Type

import pytest

from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer, McpFindingKind, McpServerOwner


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (McpAnswer.ACCEPT, "accept"),
            (McpAnswer.SKIP, "skip"),
            (McpFindingKind.CREDENTIAL, "credential"),
            (McpFindingKind.EXTERNAL_CONTENT, "external-content"),
            (McpFindingKind.NOT_HTTPS, "not-https"),
            (McpFindingKind.REMOTE_HOST, "remote-host"),
            (McpFindingKind.SCAN_PATTERN, "scan-pattern"),
            (McpFindingKind.UNPINNED_PACKAGE, "unpinned-package"),
            (McpServerOwner.HARNESS, "harness"),
            (McpServerOwner.PACK, "pack"),
            (McpServerOwner.TEAM, "team"),
        ],
    )
    def test_each_member_has_its_kebab_case_value(self, member: StrEnum, value: str) -> None:
        assert member.value == value
        assert type(member)(value) is member
        assert "_" not in value

    @pytest.mark.parametrize(
        ("enum", "values"),
        [
            (McpAnswer, ["accept", "skip"]),
            (
                McpFindingKind,
                ["credential", "external-content", "not-https", "remote-host", "scan-pattern", "unpinned-package"],
            ),
            (McpServerOwner, ["harness", "pack", "team"]),
        ],
    )
    def test_each_enum_holds_exactly_its_members(self, enum: Type[StrEnum], values: List[str]) -> None:
        assert issubclass(enum, StrEnum)
        assert sorted(member.value for member in enum) == values

    @pytest.mark.parametrize("enum", [McpAnswer, McpFindingKind, McpServerOwner])
    def test_an_unknown_value_is_refused(self, enum: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="clean"):
            enum("clean")
