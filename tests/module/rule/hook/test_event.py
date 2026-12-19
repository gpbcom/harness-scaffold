from __future__ import annotations

import json
from pathlib import Path
from typing import Union

import pytest

from hscaffold.model.module.rule.hook.enums import HookMode, HookName
from hscaffold.module.rule.hook.exception import SEHookEventUnreadableError
from hscaffold.module.rule.hook.flow import HookFlow


class TestEvent:
    @staticmethod
    def raw(cwd: Path, file_path: str, **extra: str) -> str:
        return json.dumps(
            {
                "cwd": str(cwd),
                "hook_event_name": "PostToolUse",
                "tool_name": "Edit",
                "tool_input": {"file_path": file_path},
                **extra,
            }
        )

    def test_a_post_tool_use_event_is_read(self, tmp_path: Path) -> None:
        raw = self.raw(tmp_path, str(tmp_path / "src" / "app.py"))

        event = HookFlow().read_event(HookName.FORMAT_EDITED, raw, "claude-code")

        assert event.name == HookName.FORMAT_EDITED
        assert event.tool == "claude-code"
        assert event.cwd == str(tmp_path)
        assert event.paths == ["src/app.py"]
        assert event.agent_id is None

    def test_a_subagent_stop_event_keeps_its_agent_id(self, tmp_path: Path) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "hook_event_name": "SubagentStop", "agent_id": "agent-7"})

        event = HookFlow().read_event(HookName.CHECK_TOUCHED, raw, "claude-code")

        assert event.agent_id == "agent-7"
        assert event.paths == []

    @pytest.mark.parametrize("agent_id", ["", "   ", 3, None])
    def test_an_agent_id_that_is_not_a_string_is_dropped(self, tmp_path: Path, agent_id: Union[str, int, None]) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "agent_id": agent_id})

        event = HookFlow().read_event(HookName.CHECK_TOUCHED, raw, "claude-code")

        assert event.agent_id is None

    def test_an_absolute_path_is_made_relative_and_posix(self, tmp_path: Path) -> None:
        file_path = tmp_path / "a" / "b" / "c.py"

        event = HookFlow().read_event(HookName.FORMAT_EDITED, self.raw(tmp_path, str(file_path)), "claude-code")

        assert event.paths == ["a/b/c.py"]
        assert "\\" not in event.paths[0]

    def test_a_relative_path_is_taken_from_the_working_folder(self, tmp_path: Path) -> None:
        event = HookFlow().read_event(HookName.FORMAT_EDITED, self.raw(tmp_path, "src/app.py"), "claude-code")

        assert event.paths == ["src/app.py"]

    def test_a_notebook_path_is_read(self, tmp_path: Path) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "tool_input": {"notebook_path": str(tmp_path / "n.ipynb")}})

        event = HookFlow().read_event(HookName.FORMAT_EDITED, raw, "claude-code")

        assert event.paths == ["n.ipynb"]

    def test_a_path_outside_the_working_folder_gives_no_path(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()

        event = HookFlow().read_event(
            HookName.FORMAT_EDITED, self.raw(project, str(tmp_path / "other" / "x.py")), "claude-code"
        )

        assert event.paths == []

    def test_an_event_without_a_file_gives_no_path(self, tmp_path: Path) -> None:
        event = HookFlow().read_event(HookName.FORMAT_EDITED, json.dumps({"cwd": str(tmp_path)}), "claude-code")

        assert event.paths == []

    @pytest.mark.parametrize(
        "raw",
        [
            "{not json",
            "",
            "[]",
            '["cwd"]',
            "{}",
            '{"cwd": ""}',
            '{"cwd": 3}',
            '{"hook_event_name": "PostToolUse"}',
        ],
    )
    def test_an_unreadable_event_is_refused(self, raw: str) -> None:
        with pytest.raises(SEHookEventUnreadableError):
            HookFlow().read_event(HookName.FORMAT_EDITED, raw, "claude-code")

    @pytest.mark.parametrize(("tool", "expected"), [("claude", "claude-code"), ("claude-code", "claude-code")])
    def test_the_event_names_the_tool_of_the_mapping(self, tmp_path: Path, tool: str, expected: str) -> None:
        event = HookFlow().read_event(HookName.FORMAT_EDITED, self.raw(tmp_path, "a.py"), tool)

        assert event.tool == expected

    def test_an_unknown_tool_is_read_as_claude_code(self, tmp_path: Path) -> None:
        event = HookFlow().read_event(HookName.FORMAT_EDITED, self.raw(tmp_path, "a.py"), "nope")

        assert event.tool == "claude-code"

    def test_the_mode_is_local_by_default_and_kept_when_given(self, tmp_path: Path) -> None:
        raw = self.raw(tmp_path, "a.py")

        assert HookFlow().read_event(HookName.FORMAT_EDITED, raw, "claude-code").mode == HookMode.LOCAL
        assert HookFlow().read_event(HookName.FORMAT_EDITED, raw, "claude-code", HookMode.CI).mode == HookMode.CI

    def test_a_shell_event_keeps_its_command(self, tmp_path: Path) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "tool_name": "Bash", "tool_input": {"command": "git status"}})

        event = HookFlow().read_event(HookName.GUARD_GIT, raw, "claude-code")

        assert event.command == "git status"
        assert event.tool_name == "Bash"

    def test_an_unreadable_event_keeps_the_cause_of_the_mapping(self, tmp_path: Path) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "tool_name": "Bash", "tool_input": {}})

        with pytest.raises(SEHookEventUnreadableError) as raised:
            HookFlow().read_event(HookName.GUARD_GIT, raw, "claude-code")

        assert raised.value.cause
        assert raised.value.action
        assert raised.value.__cause__ is not None
