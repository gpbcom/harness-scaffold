from __future__ import annotations

import pytest

from hscaffold.model.core.file.enums import CommentStyle, ManagedFileKind


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [(CommentStyle.HASH, "hash"), (CommentStyle.MARKUP, "markup"), (CommentStyle.SLASH, "slash")],
    )
    def test_each_comment_style_has_its_kebab_case_value(self, member: CommentStyle, value: str) -> None:
        assert member.value == value
        assert CommentStyle(value) is member

    def test_the_comment_style_has_three_members(self) -> None:
        assert len(list(CommentStyle)) == 3

    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (ManagedFileKind.AGENT, "agent"),
            (ManagedFileKind.CI, "ci"),
            (ManagedFileKind.COMMAND, "command"),
            (ManagedFileKind.HOOK, "hook"),
            (ManagedFileKind.INSTRUCTIONS, "instructions"),
            (ManagedFileKind.PERMISSIONS, "permissions"),
            (ManagedFileKind.RULE, "rule"),
            (ManagedFileKind.SKELETON, "skeleton"),
            (ManagedFileKind.SKILL, "skill"),
        ],
    )
    def test_each_managed_file_kind_has_its_kebab_case_value(self, member: ManagedFileKind, value: str) -> None:
        assert member.value == value
        assert ManagedFileKind(value) is member

    def test_the_managed_file_kind_has_nine_members(self) -> None:
        assert len(list(ManagedFileKind)) == 9

    def test_every_managed_file_kind_value_is_unique(self) -> None:
        values = [kind.value for kind in ManagedFileKind]
        assert len(set(values)) == len(values)

    def test_an_unknown_managed_file_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="storage"):
            ManagedFileKind("storage")
