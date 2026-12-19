from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.rule.hook import HookCommand

ALL_NAMES = [
    "check-touched",
    "format-edited",
    "guard-confirm",
    "guard-git",
    "guard-ownership",
    "guard-role",
    "sync-branches",
]
ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestHookCommand:
    def _invoke(self, arguments: List[str], stdin: str = "") -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input=stdin)

    def _event(self, folder: Path, file_name: str = "notes.md") -> str:
        path = folder / file_name
        path.write_text("# Notes\n", encoding="utf-8")
        return json.dumps(
            {
                "hook_event_name": "PostToolUse",
                "tool_name": "Edit",
                "tool_input": {"file_path": str(path)},
                "cwd": str(folder),
            }
        )

    def test_the_hook_command_is_a_lifecycle_command_named_hook(self) -> None:
        assert isinstance(HookCommand(), LifecycleCommand)
        assert HookCommand.NAME == "hook"

    def test_the_callback_is_the_bound_hook(self) -> None:
        command = HookCommand()
        assert command.callback() == command.hook

    def test_register_adds_a_command_named_hook_with_its_help(self) -> None:
        app = typer.Typer(add_completion=False)
        HookCommand().register(app)
        helps = {info.name: info.help for info in app.registered_commands}
        assert helps.get("hook") == HookCommand.HELP

    def test_the_hook_command_appears_in_the_help_of_hscaffold(self) -> None:
        result = self._invoke(["--help"])
        assert result.exit_code == 0
        assert "hook" in result.stdout

    def test_list_prints_every_hook_and_exits_zero(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        result = self._invoke(["hook", "--list"])
        assert result.exit_code == 0
        for name in ALL_NAMES:
            assert name in result.output

    def test_an_unknown_hook_exits_two_and_names_the_known_hooks(self) -> None:
        result = self._invoke(["hook", "no-such-hook"])
        assert result.exit_code == 2
        for name in ALL_NAMES:
            assert name in result.output

    def test_format_edited_given_broken_json_fails_open(self) -> None:
        result = self._invoke(["hook", "format-edited"], stdin="{not json")
        assert result.exit_code == 0

    def test_format_edited_given_a_markdown_file_exits_zero(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        result = self._invoke(["hook", "format-edited"], stdin=self._event(tmp_path))
        assert result.exit_code == 0

    def test_check_touched_outside_git_exits_zero(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        event = json.dumps({"hook_event_name": "Stop", "cwd": str(tmp_path)})
        result = self._invoke(["hook", "check-touched"], stdin=event)
        assert result.exit_code == 0

    @pytest.mark.parametrize(("tool", "mode"), [("claude", "local"), ("claude-code", "ci"), ("codex", "local")])
    def test_tool_and_mode_options_are_accepted(self, tool: str, mode: str) -> None:
        result = self._invoke(["hook", "format-edited", "--tool", tool, "--mode", mode], stdin="{not json")
        assert result.exit_code == 0

    def _shell_event(self, folder: Path, command: str) -> str:
        return json.dumps({"cwd": str(folder), "tool_name": "Bash", "tool_input": {"command": command}})

    def test_guard_git_refuses_a_push_with_exit_two_and_the_rule(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        result = self._invoke(["hook", "guard-git"], stdin=self._shell_event(tmp_path, "git push origin main"))
        assert result.exit_code == 2
        assert "BR-F6-01" in result.output

    def test_guard_git_allows_a_status(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        result = self._invoke(["hook", "guard-git"], stdin=self._shell_event(tmp_path, "git status"))
        assert result.exit_code == 0

    def test_guard_git_given_broken_json_fails_closed(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        result = self._invoke(["hook", "guard-git"], stdin="{not json")
        assert result.exit_code == 2
        assert "could not be read" in result.output

    def test_guard_role_in_ci_mode_refuses_a_tool_with_no_role(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        monkeypatch.delenv("HSCAFFOLD_AGENT_ROLE", raising=False)
        result = self._invoke(["hook", "guard-role", "--mode", "ci"], stdin=self._shell_event(tmp_path, "ls"))
        assert result.exit_code == 2
        assert "REQ-T13-05" in result.output

    def test_guard_role_in_local_mode_allows_the_same_event(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        monkeypatch.delenv("HSCAFFOLD_AGENT_ROLE", raising=False)
        result = self._invoke(["hook", "guard-role"], stdin=self._shell_event(tmp_path, "ls"))
        assert result.exit_code == 0

    @pytest.mark.parametrize("mode", ["staging", "", "CI2"])
    def test_a_mode_other_than_local_or_ci_is_refused(self, mode: str) -> None:
        result = self._invoke(["hook", "format-edited", "--mode", mode], stdin="{}")
        assert result.exit_code == 2

    def test_the_default_tool_is_claude_code(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        default = self._invoke(["hook", "guard-git"], stdin=self._shell_event(tmp_path, "git push"))
        explicit = self._invoke(
            ["hook", "guard-git", "--tool", "claude-code"], stdin=self._shell_event(tmp_path, "git push")
        )
        assert default.exit_code == explicit.exit_code == 2
        assert default.output == explicit.output
