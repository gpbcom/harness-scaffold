from __future__ import annotations

import json
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from tests.extension.adapter.ai.claude.project_only import ClaudeCodeProjectOnlyAdapter


class TestClaudeCodeAdapterSettings:
    DENY = [
        "Bash(git commit:*)",
        "Bash(git merge:*)",
        "Bash(git rebase:*)",
        "Bash(git stash:*)",
        "Bash(git reset:*)",
        "Bash(git push:*)",
    ]

    def _permissions(self, settings: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        permissions = settings["permissions"]
        assert isinstance(permissions, dict)
        return permissions

    def test_the_rendered_settings_allow_only_the_read_only_doctor(
        self, harness_settings: Dict[str, JsonValue]
    ) -> None:
        assert self._permissions(harness_settings)["allow"] == ["Bash(hscaffold doctor)"]
        assert ClaudeCodeAdapter.READ_ONLY_ALLOW == ("Bash(hscaffold doctor)",)

    def test_the_rendered_settings_deny_exactly_the_six_forbidden_git_actions(
        self, harness_settings: Dict[str, JsonValue]
    ) -> None:
        assert self._permissions(harness_settings)["deny"] == self.DENY

    def test_every_catalogue_hook_sits_under_their_event(self, harness_settings: Dict[str, JsonValue]) -> None:
        hooks = harness_settings["hooks"]
        assert isinstance(hooks, dict)
        for name, event in ClaudeCodeAdapter.HOOK_EVENTS.items():
            entries = hooks[event]
            assert isinstance(entries, list)
            commands = []
            for entry in entries:
                assert isinstance(entry, dict)
                inner = entry["hooks"]
                assert isinstance(inner, list)
                for hook in inner:
                    assert isinstance(hook, dict)
                    commands.append(hook["command"])
            assert f"hscaffold hook {name}" in commands

    def _entries_of(self, settings: Dict[str, JsonValue], name: str) -> List[Dict[str, JsonValue]]:
        hooks = settings["hooks"]
        assert isinstance(hooks, dict)
        entries = hooks[ClaudeCodeAdapter.HOOK_EVENTS[name]]
        assert isinstance(entries, list)
        found: List[Dict[str, JsonValue]] = []
        for entry in entries:
            assert isinstance(entry, dict)
            inner = entry["hooks"]
            assert isinstance(inner, list)
            if any(isinstance(hook, dict) and hook["command"] == f"hscaffold hook {name}" for hook in inner):
                found.append(entry)
        return found

    @pytest.mark.parametrize(
        ("name", "timeout_s"),
        [
            ("guard-git", 10),
            ("guard-confirm", 10),
            ("guard-ownership", 10),
            ("sync-branches", 10),
            ("check-touched", 300),
        ],
    )
    def test_each_local_hook_keeps_its_command_and_has_its_timeout(
        self, harness_settings: Dict[str, JsonValue], name: str, timeout_s: int
    ) -> None:
        entries = self._entries_of(harness_settings, name)

        assert len(entries) == 1
        expected: Dict[str, JsonValue] = {"type": "command", "command": f"hscaffold hook {name}", "timeout": timeout_s}
        if name.startswith("guard-"):
            expected["onFailure"] = "block"
        assert expected in entries[0]["hooks"]  # type: ignore[operator]

    def test_the_format_edited_hook_has_no_timeout(self, harness_settings: Dict[str, JsonValue]) -> None:
        entries = self._entries_of(harness_settings, "format-edited")

        assert len(entries) == 1
        assert entries[0]["matcher"] == "Write|Edit"
        assert entries[0]["hooks"] == [{"type": "command", "command": "hscaffold hook format-edited"}]

    def test_the_ownership_guard_matches_the_four_editing_tools(self, harness_settings: Dict[str, JsonValue]) -> None:
        entries = self._entries_of(harness_settings, "guard-ownership")

        assert entries[0]["matcher"] == "Edit|Write|MultiEdit|NotebookEdit"

    def test_the_environment_holds_the_three_keys(self, harness_settings: Dict[str, JsonValue]) -> None:
        assert harness_settings["env"] == {
            "BASH_DEFAULT_TIMEOUT_MS": "7200000",
            "BASH_MAX_TIMEOUT_MS": "7200000",
            "HSCAFFOLD_WORKTREE_BASE": ".claude/worktrees",
        }

    def test_the_status_line_is_the_hscaffold_command(self, harness_settings: Dict[str, JsonValue]) -> None:
        assert harness_settings["statusLine"] == {"type": "command", "command": "hscaffold status-line"}

    def test_the_ci_settings_hold_the_guard_role_hook(
        self, renderer: TemplateRenderer, project_config: HarnessConfig
    ) -> None:
        settings = json.loads(renderer.render("claude-code/ci-settings", project_config).text)

        assert settings["hooks"]["PreToolUse"] == [
            {
                "matcher": "*",
                "hooks": [
                    {
                        "type": "command",
                        "command": "hscaffold hook guard-role --mode ci",
                        "timeout": 10,
                        "onFailure": "block",
                    }
                ],
            }
        ]

    def test_the_local_settings_call_guard_confirm_after_guard_git_on_bash(
        self, harness_settings: Dict[str, JsonValue]
    ) -> None:
        assert ClaudeCodeAdapter.HOOK_EVENTS["guard-confirm"] == "PreToolUse"
        entries = self._entries_of(harness_settings, "guard-confirm")

        assert len(entries) == 1
        assert entries[0]["matcher"] == "Bash"
        assert entries[0]["hooks"][-2:] == [  # type: ignore[index]
            {"type": "command", "command": "hscaffold hook guard-git", "timeout": 10, "onFailure": "block"},
            {"type": "command", "command": "hscaffold hook guard-confirm", "timeout": 10, "onFailure": "block"},
        ]

    def test_the_ci_settings_stay_without_guard_confirm(
        self, renderer: TemplateRenderer, project_config: HarnessConfig
    ) -> None:
        text = renderer.render("claude-code/ci-settings", project_config).text

        assert "guard-confirm" not in text

    def test_settings_without_guard_confirm_are_flagged(
        self, adapter: ClaudeCodeAdapter, harness_settings: Dict[str, JsonValue]
    ) -> None:
        settings = json.loads(json.dumps(harness_settings))
        for entry in settings["hooks"]["PreToolUse"]:
            entry["hooks"] = [hook for hook in entry["hooks"] if hook["command"] != "hscaffold hook guard-confirm"]

        problems = adapter.settings_problems(settings)

        assert any("guard-confirm" in problem for problem in problems)

    def test_the_ci_settings_deny_exactly_the_twelve_reserved_actions(
        self, renderer: TemplateRenderer, project_config: HarnessConfig
    ) -> None:
        settings = json.loads(renderer.render("claude-code/ci-settings", project_config).text)

        assert tuple(settings["permissions"]["deny"]) == ClaudeCodeAdapter.CI_DENY
        assert len(ClaudeCodeAdapter.CI_DENY) == 12
        assert len(set(ClaudeCodeAdapter.CI_DENY)) == 12

    def test_the_mcp_file_renders_an_empty_server_list(
        self, renderer: TemplateRenderer, project_config: HarnessConfig
    ) -> None:
        assert json.loads(renderer.render("claude-code/mcp", project_config).text) == {"mcpServers": {}}

    @pytest.mark.parametrize(
        ("scope", "folders", "exceptions", "key_managed"),
        [
            (
                AiToolScope.PROJECT,
                [".claude"],
                [".claude/settings.local.json", ".claude/worktrees/"],
                [".claude/settings.json", ".mcp.json"],
            ),
            (AiToolScope.GLOBAL, [], [], []),
        ],
    )
    def test_the_folders_exceptions_and_key_managed_paths_of_each_scope(
        self,
        adapter: ClaudeCodeAdapter,
        scope: AiToolScope,
        folders: List[str],
        exceptions: List[str],
        key_managed: List[str],
    ) -> None:
        assert adapter.tool_folders(scope) == folders
        assert adapter.folder_exceptions(scope) == exceptions
        assert adapter.key_managed_paths(scope) == key_managed

    @pytest.mark.parametrize("operation", ["tool_folders", "folder_exceptions", "key_managed_paths"])
    def test_an_undeclared_scope_is_refused(self, operation: str) -> None:
        with pytest.raises(SEAdapterScopeUnsupported):
            getattr(ClaudeCodeProjectOnlyAdapter(), operation)(AiToolScope.GLOBAL)

    def test_the_rendered_settings_have_no_problem(
        self, adapter: ClaudeCodeAdapter, harness_settings: Dict[str, JsonValue]
    ) -> None:
        assert adapter.settings_problems(harness_settings) == []

    def test_the_rendered_settings_with_the_teams_own_entries_have_no_problem(
        self, adapter: ClaudeCodeAdapter, harness_settings: Dict[str, JsonValue], team_settings: Dict[str, JsonValue]
    ) -> None:
        merged = json.loads(json.dumps(harness_settings))
        merged["permissions"]["allow"].append("Bash(npm test)")
        merged["hooks"]["PreToolUse"].append(team_settings["hooks"]["PreToolUse"][0])  # type: ignore[index,call-overload]

        assert adapter.settings_problems(merged) == []

    @pytest.mark.parametrize(
        ("allow", "hooks", "expected"),
        [
            (
                ["Bash(git push:*)"],
                [],
                ["allow entry wider than the read-only list: Bash(git push:*)"],
            ),
            (["Bash"], [], ["allow entry wider than the read-only list: Bash"]),
            (
                [],
                ["hscaffold hook unknown"],
                ["hook command not in the catalogue: hscaffold hook unknown"],
            ),
        ],
    )
    def test_a_wide_allow_entry_or_an_unknown_hook_is_a_problem(
        self,
        adapter: ClaudeCodeAdapter,
        harness_settings: Dict[str, JsonValue],
        allow: List[str],
        hooks: List[str],
        expected: List[str],
    ) -> None:
        settings = json.loads(json.dumps(harness_settings))
        settings["permissions"]["allow"] += allow
        settings["hooks"]["PreToolUse"] += [
            {"matcher": "Bash", "hooks": [{"type": "command", "command": command}]} for command in hooks
        ]

        assert adapter.settings_problems(settings) == expected

    def test_a_known_hook_followed_by_options_is_no_problem(
        self, adapter: ClaudeCodeAdapter, harness_settings: Dict[str, JsonValue]
    ) -> None:
        settings = json.loads(json.dumps(harness_settings))
        settings["hooks"]["PreToolUse"].append(
            {"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard-role --mode ci"}]}
        )

        assert adapter.settings_problems(settings) == []

    def test_an_unknown_hook_followed_by_options_is_still_a_problem(
        self, adapter: ClaudeCodeAdapter, harness_settings: Dict[str, JsonValue]
    ) -> None:
        settings = json.loads(json.dumps(harness_settings))
        settings["hooks"]["PreToolUse"].append(
            {"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook unknown --tool codex"}]}
        )

        assert adapter.settings_problems(settings) == [
            "hook command not in the catalogue: hscaffold hook unknown --tool codex"
        ]

    def test_the_problems_are_sorted(self, adapter: ClaudeCodeAdapter) -> None:
        settings: Dict[str, JsonValue] = {
            "permissions": {"allow": ["Bash(git push:*)", "Bash"]},
            "hooks": {
                "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook zzz"}]}]
            },
        }

        problems = adapter.settings_problems(settings)

        assert problems == sorted(problems)
        assert len(problems) == 3
