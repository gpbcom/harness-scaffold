from __future__ import annotations

import json
from pathlib import Path
from typing import Union

import pytest

from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.module.rule.hook.event.reader import HookEventReader
from hscaffold.module.rule.hook.exception import SEHookEventUnreadableError


class TestHookEventReader:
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

        event = HookEventReader().read(HookName.FORMAT_EDITED, raw, "claude-code")

        assert event.name == HookName.FORMAT_EDITED
        assert event.tool == "claude-code"
        assert event.cwd == str(tmp_path)
        assert event.paths == ["src/app.py"]
        assert event.agent_id is None

    def test_a_subagent_stop_event_keeps_its_agent_id(self, tmp_path: Path) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "hook_event_name": "SubagentStop", "agent_id": "agent-7"})

        event = HookEventReader().read(HookName.CHECK_TOUCHED, raw, "claude-code")

        assert event.agent_id == "agent-7"
        assert event.paths == []

    @pytest.mark.parametrize("agent_id", ["", "   ", 3, None])
    def test_an_agent_id_that_is_not_a_string_is_dropped(self, tmp_path: Path, agent_id: Union[str, int, None]) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "agent_id": agent_id})

        event = HookEventReader().read(HookName.CHECK_TOUCHED, raw, "claude-code")

        assert event.agent_id is None

    def test_an_absolute_path_is_made_relative_and_posix(self, tmp_path: Path) -> None:
        file_path = tmp_path / "a" / "b" / "c.py"

        event = HookEventReader().read(HookName.FORMAT_EDITED, self.raw(tmp_path, str(file_path)), "claude-code")

        assert event.paths == ["a/b/c.py"]
        assert "\\" not in event.paths[0]

    def test_a_relative_path_is_taken_from_the_working_folder(self, tmp_path: Path) -> None:
        event = HookEventReader().read(HookName.FORMAT_EDITED, self.raw(tmp_path, "src/app.py"), "claude-code")

        assert event.paths == ["src/app.py"]

    def test_a_notebook_path_is_read(self, tmp_path: Path) -> None:
        raw = json.dumps({"cwd": str(tmp_path), "tool_input": {"notebook_path": str(tmp_path / "n.ipynb")}})

        event = HookEventReader().read(HookName.FORMAT_EDITED, raw, "claude-code")

        assert event.paths == ["n.ipynb"]

    def test_a_path_outside_the_working_folder_gives_no_path(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()

        event = HookEventReader().read(
            HookName.FORMAT_EDITED, self.raw(project, str(tmp_path / "other" / "x.py")), "claude-code"
        )

        assert event.paths == []

    def test_an_event_without_a_file_gives_no_path(self, tmp_path: Path) -> None:
        event = HookEventReader().read(HookName.FORMAT_EDITED, json.dumps({"cwd": str(tmp_path)}), "claude-code")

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
            HookEventReader().read(HookName.FORMAT_EDITED, raw, "claude-code")
