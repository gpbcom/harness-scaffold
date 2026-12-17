from __future__ import annotations

# Standard library imports
import copy
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.settings.merge.merge import SettingsMerge


class TestSettingsMerge:
    HARNESS_HOOK: ClassVar[Dict[str, JsonValue]] = {
        "matcher": "Bash",
        "hooks": [{"type": "command", "command": "harness-guard"}],
    }
    TEAM_HOOK: ClassVar[Dict[str, JsonValue]] = {
        "matcher": "Edit",
        "hooks": [{"type": "command", "command": "team-lint"}],
    }

    def harness_part(self) -> Dict[str, JsonValue]:
        return {
            "permissions": {"allow": ["Bash(ls:*)"], "deny": ["Bash(git push:*)"]},
            "hooks": {"PreToolUse": [copy.deepcopy(self.HARNESS_HOOK)]},
            "env": {"BASH_MAX_TIMEOUT_MS": 600000},
        }

    def team_part(self) -> Dict[str, JsonValue]:
        return {
            "model": "team-model",
            "permissions": {"allow": ["Bash(make:*)"]},
            "hooks": {"PreToolUse": [copy.deepcopy(self.TEAM_HOOK)]},
        }

    def test_the_teams_entries_are_kept_and_the_harness_items_added_once(self) -> None:
        merged = SettingsMerge().merge(self.team_part(), self.harness_part())
        assert merged["permissions"] == {"allow": ["Bash(make:*)", "Bash(ls:*)"], "deny": ["Bash(git push:*)"]}
        assert merged["hooks"] == {"PreToolUse": [self.TEAM_HOOK, self.HARNESS_HOOK]}

    def test_a_harness_item_already_present_is_not_added_again(self) -> None:
        current: Dict[str, JsonValue] = {"permissions": {"allow": ["Bash(ls:*)", "Bash(make:*)"]}}
        merged = SettingsMerge().merge(current, {"permissions": {"allow": ["Bash(ls:*)"]}})
        assert merged == {"permissions": {"allow": ["Bash(ls:*)", "Bash(make:*)"]}}

    def test_merging_the_result_again_gives_an_equal_dict(self) -> None:
        merge = SettingsMerge()
        once = merge.merge(self.team_part(), self.harness_part())
        assert merge.merge(once, self.harness_part()) == once

    def test_the_teams_keys_keep_their_order_and_the_harness_keys_come_after(self) -> None:
        current: Dict[str, JsonValue] = {"zeta": 1, "alpha": 2}
        merged = SettingsMerge().merge(current, {"beta": 3, "alpha": 9, "gamma": 4})
        assert list(merged) == ["zeta", "alpha", "beta", "gamma"]

    def test_a_harness_scalar_wins_over_a_team_change(self) -> None:
        merged = SettingsMerge().merge({"env": {"BASH_MAX_TIMEOUT_MS": 1}}, self.harness_part())
        assert merged["env"] == {"BASH_MAX_TIMEOUT_MS": 600000}

    def test_nested_dicts_merge_recursively(self) -> None:
        current: Dict[str, JsonValue] = {"a": {"b": {"team": 1}}}
        merged = SettingsMerge().merge(current, {"a": {"b": {"harness": 2}, "c": 3}})
        assert merged == {"a": {"b": {"team": 1, "harness": 2}, "c": 3}}

    def test_the_inputs_are_not_mutated(self) -> None:
        current, harness = self.team_part(), self.harness_part()
        current_copy, harness_copy = copy.deepcopy(current), copy.deepcopy(harness)
        merged = SettingsMerge().merge(current, harness)
        merged["permissions"]["allow"].append("changed")  # type: ignore[index, union-attr, call-overload]
        assert current == current_copy
        assert harness == harness_copy

    def test_removal_drops_only_the_harness_items_and_keys(self) -> None:
        merged = SettingsMerge().merge(self.team_part(), self.harness_part())
        assert SettingsMerge().remove(merged, self.harness_part()) == self.team_part()

    def test_a_container_emptied_by_the_removal_is_dropped(self) -> None:
        merged = SettingsMerge().merge({"model": "m"}, self.harness_part())
        assert SettingsMerge().remove(merged, self.harness_part()) == {"model": "m"}

    def test_a_container_still_holding_team_entries_stays(self) -> None:
        current: Dict[str, JsonValue] = {
            "permissions": {"allow": ["Bash(ls:*)", "Bash(make:*)"], "deny": ["Bash(git push:*)"]}
        }
        removed = SettingsMerge().remove(current, self.harness_part())
        assert removed == {"permissions": {"allow": ["Bash(make:*)"]}}

    @pytest.mark.parametrize("current", [{}, {"model": "m"}, {"permissions": {"allow": ["x"]}}])
    def test_removing_a_part_that_was_never_held_gives_an_equal_dict(self, current: Dict[str, JsonValue]) -> None:
        harness: Dict[str, JsonValue] = {"hooks": {"PreToolUse": [self.HARNESS_HOOK]}, "env": {"A": 1}}
        assert SettingsMerge().remove(current, harness) == current

    def test_the_removal_does_not_mutate_its_inputs(self) -> None:
        current = SettingsMerge().merge(self.team_part(), self.harness_part())
        current_copy = copy.deepcopy(current)
        harness = self.harness_part()
        SettingsMerge().remove(current, harness)
        assert current == current_copy
        assert harness == self.harness_part()

    def test_a_merged_document_has_no_differences(self) -> None:
        merged = SettingsMerge().merge(self.team_part(), self.harness_part())
        assert SettingsMerge().differences(merged, self.harness_part()) == []

    def test_a_removed_deny_entry_is_named_by_its_json_item(self) -> None:
        current = SettingsMerge().merge(self.team_part(), self.harness_part())
        current["permissions"]["deny"] = []  # type: ignore[index, call-overload]
        assert SettingsMerge().differences(current, self.harness_part()) == ['permissions.deny["Bash(git push:*)"]']

    def test_a_hook_item_pointed_elsewhere_is_named_by_its_json_item(self) -> None:
        current = SettingsMerge().merge(self.team_part(), self.harness_part())
        current["hooks"] = {
            "PreToolUse": [
                self.TEAM_HOOK,
                {"matcher": "Bash", "hooks": [{"type": "command", "command": "elsewhere"}]},
            ]
        }
        expected = 'hooks.PreToolUse[{"hooks": [{"command": "harness-guard", "type": "command"}], "matcher": "Bash"}]'
        assert SettingsMerge().differences(current, self.harness_part()) == [expected]

    @pytest.mark.parametrize(
        ("current", "expected"),
        [
            ({"env": {"BASH_MAX_TIMEOUT_MS": 1}}, ["env.BASH_MAX_TIMEOUT_MS"]),
            ({"env": {}}, ["env.BASH_MAX_TIMEOUT_MS"]),
            ({"env": "text"}, ["env"]),
            ({}, ["env"]),
        ],
    )
    def test_a_changed_scalar_or_a_missing_key_is_named_by_its_dotted_path(
        self, current: Dict[str, JsonValue], expected: List[str]
    ) -> None:
        assert SettingsMerge().differences(current, {"env": {"BASH_MAX_TIMEOUT_MS": 600000}}) == expected

    def test_the_differences_are_sorted(self) -> None:
        harness: Dict[str, JsonValue] = {"zeta": 1, "alpha": 2, "mid": {"b": 1, "a": 2}}
        assert SettingsMerge().differences({}, harness) == ["alpha", "mid", "zeta"]
        assert SettingsMerge().differences({"mid": {}}, harness) == ["alpha", "mid.a", "mid.b", "zeta"]
