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

    def test_list_prints_both_hooks_and_exits_zero(self) -> None:
        result = self._invoke(["hook", "--list"])
        assert result.exit_code == 0
        assert "format-edited" in result.output
        assert "check-touched" in result.output

    def test_an_unknown_hook_exits_two_and_names_the_known_hooks(self) -> None:
        result = self._invoke(["hook", "no-such-hook"])
        assert result.exit_code == 2
        assert "format-edited" in result.output
        assert "check-touched" in result.output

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

    @pytest.mark.parametrize(("tool", "mode"), [("claude", "local"), ("claude", "ci"), ("codex", "local")])
    def test_tool_and_mode_options_are_accepted(self, tool: str, mode: str) -> None:
        result = self._invoke(["hook", "format-edited", "--tool", tool, "--mode", mode], stdin="{not json")
        assert result.exit_code == 0
