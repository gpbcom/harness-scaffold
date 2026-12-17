from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.git.enums import GitHost


class TestEnums:
    def test_git_host_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in GitHost] == [
            ("GITHUB", "github"),
            ("GITLAB", "gitlab"),
            ("BITBUCKET", "bitbucket"),
            ("PLAIN", "plain"),
        ]

    def test_git_host_is_a_str_enum(self) -> None:
        assert issubclass(GitHost, StrEnum)

    def test_git_host_values_are_unique(self) -> None:
        values = [member.value for member in GitHost]
        assert len(values) == len(set(values))
