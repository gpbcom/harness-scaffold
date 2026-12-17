from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.refusal.enums import GitAction


class TestEnums:
    def test_the_git_actions_have_their_values(self) -> None:
        assert GitAction.COMMIT.value == "commit"
        assert GitAction.MERGE.value == "merge"
        assert GitAction.PUSH.value == "push"
        assert GitAction.REBASE.value == "rebase"
        assert GitAction.RESET.value == "reset"
        assert GitAction.STASH.value == "stash"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [action.value for action in GitAction] == ["commit", "merge", "push", "rebase", "reset", "stash"]

    @pytest.mark.parametrize("enum_class", [GitAction])
    def test_every_value_is_kebab_case(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all("_" not in value and value == value.lower() for value in values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert GitAction("rebase") is GitAction.REBASE

    def test_a_member_equals_its_value_string(self) -> None:
        assert GitAction.PUSH == "push"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="checkout"):
            GitAction("checkout")
