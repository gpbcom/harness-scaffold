from __future__ import annotations

# Standard library imports
import copy
import json
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.settings.settings import SettingsFile


class TestSettingsFileMerge:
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

    def current_file(self, tmp_path: Path, current: Dict[str, JsonValue]) -> Path:
        path = tmp_path / "settings.json"
        path.write_text(SettingsFile().to_text(current), encoding="utf-8")
        return path

    def held(self, path: Path) -> Dict[str, JsonValue]:
        data: Dict[str, JsonValue] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        return data

    def merged(
        self, tmp_path: Path, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]
    ) -> Dict[str, JsonValue]:
        path = self.current_file(tmp_path, current)
        SettingsFile().upgrade(path, harness)
        return self.held(path)

    def removed(
        self, tmp_path: Path, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]
    ) -> Dict[str, JsonValue]:
        path = self.current_file(tmp_path, current)
        SettingsFile().uninstall(path, harness)
        return self.held(path)

    def test_the_teams_entries_are_kept_and_the_harness_items_added_once(self, tmp_path: Path) -> None:
        merged = self.merged(tmp_path, self.team_part(), self.harness_part())
        assert merged["permissions"] == {"allow": ["Bash(make:*)", "Bash(ls:*)"], "deny": ["Bash(git push:*)"]}
        assert merged["hooks"] == {"PreToolUse": [self.TEAM_HOOK, self.HARNESS_HOOK]}

    def test_a_harness_item_already_present_is_not_added_again(self, tmp_path: Path) -> None:
        current: Dict[str, JsonValue] = {"permissions": {"allow": ["Bash(ls:*)", "Bash(make:*)"]}}
        merged = self.merged(tmp_path, current, {"permissions": {"allow": ["Bash(ls:*)"]}})
        assert merged == {"permissions": {"allow": ["Bash(ls:*)", "Bash(make:*)"]}}

    def test_merging_the_result_again_changes_nothing(self, tmp_path: Path) -> None:
        path = self.current_file(tmp_path, self.team_part())
        assert SettingsFile().upgrade(path, self.harness_part()) is True
        once = self.held(path)
        assert SettingsFile().upgrade(path, self.harness_part()) is False
        assert self.held(path) == once

    def test_the_teams_keys_keep_their_order_and_the_harness_keys_come_after(self, tmp_path: Path) -> None:
        current: Dict[str, JsonValue] = {"zeta": 1, "alpha": 2}
        merged = self.merged(tmp_path, current, {"beta": 3, "alpha": 9, "gamma": 4})
        assert list(merged) == ["zeta", "alpha", "beta", "gamma"]

    def test_a_harness_scalar_wins_over_a_team_change(self, tmp_path: Path) -> None:
        merged = self.merged(tmp_path, {"env": {"BASH_MAX_TIMEOUT_MS": 1}}, self.harness_part())
        assert merged["env"] == {"BASH_MAX_TIMEOUT_MS": 600000}

    def test_nested_dicts_merge_recursively(self, tmp_path: Path) -> None:
        current: Dict[str, JsonValue] = {"a": {"b": {"team": 1}}}
        merged = self.merged(tmp_path, current, {"a": {"b": {"harness": 2}, "c": 3}})
        assert merged == {"a": {"b": {"team": 1, "harness": 2}, "c": 3}}

    def test_the_harness_part_is_not_mutated(self, tmp_path: Path) -> None:
        harness = self.harness_part()
        path = self.current_file(tmp_path, self.team_part())
        SettingsFile().upgrade(path, harness)
        assert harness == self.harness_part()

    def test_removal_drops_only_the_harness_items_and_keys(self, tmp_path: Path) -> None:
        merged = self.merged(tmp_path, self.team_part(), self.harness_part())
        assert self.removed(tmp_path, merged, self.harness_part()) == self.team_part()

    def test_a_container_emptied_by_the_removal_is_dropped(self, tmp_path: Path) -> None:
        merged = self.merged(tmp_path, {"model": "m"}, self.harness_part())
        assert self.removed(tmp_path, merged, self.harness_part()) == {"model": "m"}

    def test_a_container_still_holding_team_entries_stays(self, tmp_path: Path) -> None:
        current: Dict[str, JsonValue] = {
            "permissions": {"allow": ["Bash(ls:*)", "Bash(make:*)"], "deny": ["Bash(git push:*)"]}
        }
        removed = self.removed(tmp_path, current, self.harness_part())
        assert removed == {"permissions": {"allow": ["Bash(make:*)"]}}

    @pytest.mark.parametrize("current", [{}, {"model": "m"}, {"permissions": {"allow": ["x"]}}])
    def test_removing_a_part_that_was_never_held_gives_an_equal_object(
        self, tmp_path: Path, current: Dict[str, JsonValue]
    ) -> None:
        harness: Dict[str, JsonValue] = {"hooks": {"PreToolUse": [self.HARNESS_HOOK]}, "env": {"A": 1}}
        assert self.removed(tmp_path, current, harness) == current

    def test_the_removal_does_not_mutate_the_harness_part(self, tmp_path: Path) -> None:
        current = self.merged(tmp_path, self.team_part(), self.harness_part())
        harness = self.harness_part()
        self.removed(tmp_path, current, harness)
        assert harness == self.harness_part()

    def test_a_merged_document_has_no_differences(self, tmp_path: Path) -> None:
        merged = self.merged(tmp_path, self.team_part(), self.harness_part())
        assert SettingsFile().differences(merged, self.harness_part()) == []

    def test_a_removed_deny_entry_is_named_by_its_json_item(self, tmp_path: Path) -> None:
        current = self.merged(tmp_path, self.team_part(), self.harness_part())
        current["permissions"]["deny"] = []  # type: ignore[index, call-overload]
        assert SettingsFile().differences(current, self.harness_part()) == ['permissions.deny["Bash(git push:*)"]']

    def test_a_hook_item_pointed_elsewhere_is_named_by_its_json_item(self, tmp_path: Path) -> None:
        current = self.merged(tmp_path, self.team_part(), self.harness_part())
        current["hooks"] = {
            "PreToolUse": [
                self.TEAM_HOOK,
                {"matcher": "Bash", "hooks": [{"type": "command", "command": "elsewhere"}]},
            ]
        }
        expected = 'hooks.PreToolUse[{"hooks": [{"command": "harness-guard", "type": "command"}], "matcher": "Bash"}]'
        assert SettingsFile().differences(current, self.harness_part()) == [expected]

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
        assert SettingsFile().differences(current, {"env": {"BASH_MAX_TIMEOUT_MS": 600000}}) == expected

    def test_the_differences_are_sorted(self) -> None:
        harness: Dict[str, JsonValue] = {"zeta": 1, "alpha": 2, "mid": {"b": 1, "a": 2}}
        assert SettingsFile().differences({}, harness) == ["alpha", "mid", "zeta"]
        assert SettingsFile().differences({"mid": {}}, harness) == ["alpha", "mid.a", "mid.b", "zeta"]
