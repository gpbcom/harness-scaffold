from __future__ import annotations

# Standard library imports
import re
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.wiring.helpers import read_json


class TestHarnessSettings:
    def hook_commands(self, event: str, name: str = "") -> List[Dict[str, JsonValue]]:
        settings = read_json(".claude/settings.json")
        entries = settings.get("hooks", {}).get(event, [])  # type: ignore[attr-defined]
        found: List[Dict[str, JsonValue]] = []
        for entry in entries:
            if name and not re.fullmatch(entry.get("matcher", ""), name):
                continue
            found.extend(entry["hooks"])
        return found

    def test_settings_allow_the_read_only_harness_commands_and_keep_the_worktree_base(self) -> None:
        settings = read_json(".claude/settings.json")
        allow = settings["permissions"]["allow"]  # type: ignore[index]
        for command in ("board.py show", "tickets.py list", "tickets.py check"):
            assert any(command in str(entry) for entry in allow), command  # type: ignore[union-attr]
        assert not any("specs.py" in str(entry) for entry in allow)  # type: ignore[union-attr]
        assert settings["worktree"]["baseRef"] == "head"  # type: ignore[index]

    def test_post_tool_use_formats_edited_files(self) -> None:
        for tool in ("Edit", "Write", "MultiEdit"):
            commands = [
                hook
                for hook in self.hook_commands("PostToolUse", tool)
                if hook.get("type") == "command"
                and "$CLAUDE_PROJECT_DIR" in str(hook.get("command"))
                and ".claude/hooks/format_edited.py" in str(hook.get("command"))
            ]
            assert commands, tool
            assert all(isinstance(hook.get("timeout"), int) for hook in commands)

    def test_subagent_stop_checks_the_touched_layer(self) -> None:
        commands = [
            hook
            for hook in self.hook_commands("SubagentStop")
            if hook.get("type") == "command"
            and "$CLAUDE_PROJECT_DIR" in str(hook.get("command"))
            and ".claude/hooks/check_touched.py" in str(hook.get("command"))
        ]
        assert commands
        assert all(isinstance(hook.get("timeout"), int) for hook in commands)

    def test_pre_tool_use_guards_the_git_commands_of_bash(self) -> None:
        commands = [
            hook
            for hook in self.hook_commands("PreToolUse", "Bash")
            if hook.get("type") == "command" and ".claude/hooks/guard_git.py" in str(hook.get("command"))
        ]
        assert commands
        assert all(isinstance(hook.get("timeout"), int) for hook in commands)

    def test_the_status_line_shows_the_branch_and_the_board(self) -> None:
        settings = read_json(".claude/settings.json")
        status_line = settings["statusLine"]  # type: ignore[index]
        assert status_line["type"] == "command"  # type: ignore[index]
        assert ".claude/scripts/reports/statusline.py" in str(status_line["command"])  # type: ignore[index]

    def test_pre_tool_use_guards_the_files_each_role_may_write(self) -> None:
        for tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
            commands = [
                hook
                for hook in self.hook_commands("PreToolUse", tool)
                if hook.get("type") == "command"
                and "$CLAUDE_PROJECT_DIR" in str(hook.get("command"))
                and ".claude/hooks/guard_ownership.py" in str(hook.get("command"))
            ]
            assert commands, tool
            assert all(isinstance(hook.get("timeout"), int) for hook in commands)

    def test_session_start_syncs_the_branches_in_the_background(self) -> None:
        commands = [
            hook
            for hook in self.hook_commands("SessionStart")
            if hook.get("type") == "command"
            and "$CLAUDE_PROJECT_DIR" in str(hook.get("command"))
            and ".claude/hooks/session/sync_branches.py" in str(hook.get("command"))
        ]
        assert commands
        assert all(isinstance(hook.get("timeout"), int) and int(str(hook.get("timeout"))) <= 10 for hook in commands)

    @pytest.mark.parametrize(
        ("event", "command", "timeout_s"),
        [("SubagentStart", "start", 1800), ("SubagentStop", "stop", 10), ("StopFailure", "signal", 10)],
    )
    def test_every_agent_goes_through_the_api_throttle(self, event: str, command: str, timeout_s: int) -> None:
        commands = [
            hook
            for hook in self.hook_commands(event)
            if hook.get("type") == "command"
            and "$CLAUDE_PROJECT_DIR" in str(hook.get("command"))
            and str(hook.get("command")).endswith(f".claude/hooks/throttle.py {command}")
        ]
        assert len(commands) == 1, event
        assert commands[0].get("timeout") == timeout_s
        assert not [entry for entry in read_json(".claude/settings.json")["hooks"][event] if "matcher" in entry]  # type: ignore[index, operator]
