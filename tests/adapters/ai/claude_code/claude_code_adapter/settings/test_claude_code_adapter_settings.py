from __future__ import annotations

import json
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.adapters.ai.claude_code.claude_code_adapter import ClaudeCodeAdapter
from hscaffold.managed.templates.template_renderer import TemplateRenderer
from hscaffold.models.ai_adapters.exceptions import SEAdapterScopeUnsupported
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from tests.adapters.ai.claude_code.claude_code_project_only_adapter import ClaudeCodeProjectOnlyAdapter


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

    def test_the_five_hooks_sit_under_their_event(self, harness_settings: Dict[str, JsonValue]) -> None:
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
            {"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard-role"}]}
        ]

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
