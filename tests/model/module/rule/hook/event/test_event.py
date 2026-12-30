from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookKind, HookMode, HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.model.module.rule.hook.event.exception import (
    SEHookEventInvalidAgentId,
    SEHookEventInvalidCommand,
    SEHookEventInvalidCwd,
    SEHookEventInvalidMode,
    SEHookEventInvalidName,
    SEHookEventInvalidPaths,
    SEHookEventInvalidTool,
    SEHookEventInvalidToolName,
)


class TestHookEvent:
    def test_defaults(self) -> None:
        event = HookEvent(name=HookName.FORMAT_EDITED, tool="claude-code", cwd="/work/project")

        assert event.name == HookName.FORMAT_EDITED
        assert event.tool == "claude-code"
        assert event.cwd == "/work/project"
        assert event.paths == []
        assert event.agent_id is None
        assert event.mode == HookMode.LOCAL
        assert event.command is None
        assert event.tool_name is None

    def test_full_valid_construction(self) -> None:
        event = HookEvent.model_validate(
            {
                "name": "check-touched",
                "tool": "  codex  ",
                "cwd": "  /work/project  ",
                "paths": ["src/a.py", "docs/b.md"],
                "agent_id": "worker-1",
                "mode": "ci",
                "command": "  git status  ",
                "tool_name": "  Bash  ",
            }
        )

        assert event.name == HookName.CHECK_TOUCHED
        assert event.tool == "codex"
        assert event.cwd == "/work/project"
        assert event.paths == ["src/a.py", "docs/b.md"]
        assert event.agent_id == "worker-1"
        assert event.mode == HookMode.CI
        assert event.command == "  git status  "
        assert event.tool_name == "Bash"

    def test_a_mode_is_accepted_as_a_member_or_as_its_value(self) -> None:
        base: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w"}

        assert HookEvent.model_validate({**base, "mode": HookMode.CI}).mode == HookMode.CI
        assert HookEvent.model_validate({**base, "mode": "ci"}).mode == HookMode.CI

    def test_the_keys_are_kebab_case_and_the_snake_case_names_are_accepted(self) -> None:
        base: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w"}
        by_alias = HookEvent.model_validate({**base, "agent-id": "a1"})
        by_name = HookEvent.model_validate({**base, "agent_id": "a1"})

        assert by_alias == by_name
        assert by_alias.model_dump(by_alias=True)["agent-id"] == "a1"

    def test_the_tool_name_key_is_kebab_case(self) -> None:
        base: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w"}
        by_alias = HookEvent.model_validate({**base, "tool-name": "Bash"})
        by_name = HookEvent.model_validate({**base, "tool_name": "Bash"})

        assert by_alias == by_name
        assert by_alias.model_dump(by_alias=True)["tool-name"] == "Bash"

    @pytest.mark.parametrize("key", ["paths", "agent_id", "mode", "command", "tool_name"])
    def test_none_becomes_the_default(self, key: str) -> None:
        data: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w", key: None}

        assert HookEvent.model_validate(data) == HookEvent(name=HookName.CHECK_TOUCHED, tool="codex", cwd="/w")

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "unknown", SEHookEventInvalidName),
            ("name", "", SEHookEventInvalidName),
            ("name", 5, SEHookEventInvalidName),
            ("name", None, SEHookEventInvalidName),
            ("tool", "", SEHookEventInvalidTool),
            ("tool", "   ", SEHookEventInvalidTool),
            ("tool", 5, SEHookEventInvalidTool),
            ("tool", None, SEHookEventInvalidTool),
            ("cwd", "", SEHookEventInvalidCwd),
            ("cwd", "   ", SEHookEventInvalidCwd),
            ("cwd", 5, SEHookEventInvalidCwd),
            ("cwd", None, SEHookEventInvalidCwd),
            ("paths", "src/a.py", SEHookEventInvalidPaths),
            ("paths", [""], SEHookEventInvalidPaths),
            ("paths", ["  "], SEHookEventInvalidPaths),
            ("paths", [5], SEHookEventInvalidPaths),
            ("paths", 5, SEHookEventInvalidPaths),
            ("agent_id", "", SEHookEventInvalidAgentId),
            ("agent_id", "   ", SEHookEventInvalidAgentId),
            ("agent_id", 5, SEHookEventInvalidAgentId),
            ("agent_id", True, SEHookEventInvalidAgentId),
            ("mode", "remote", SEHookEventInvalidMode),
            ("mode", "", SEHookEventInvalidMode),
            ("mode", 5, SEHookEventInvalidMode),
            ("command", "", SEHookEventInvalidCommand),
            ("command", "   ", SEHookEventInvalidCommand),
            ("command", 5, SEHookEventInvalidCommand),
            ("command", True, SEHookEventInvalidCommand),
            ("tool_name", "", SEHookEventInvalidToolName),
            ("tool_name", "   ", SEHookEventInvalidToolName),
            ("tool_name", 5, SEHookEventInvalidToolName),
            ("tool_name", True, SEHookEventInvalidToolName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w"}
        data[field] = value

        with pytest.raises(exception):
            HookEvent.model_validate(data)

    def test_the_name_error_lists_the_eight_hook_names(self) -> None:
        with pytest.raises(SEHookEventInvalidName) as raised:
            HookEvent.model_validate({"name": "unknown", "tool": "codex", "cwd": "/w"})

        assert (
            "Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, "
            "notify or sync-branches." in str(raised.value)
        )

    @pytest.mark.parametrize(
        ("name", "kind"),
        [
            ("guard-git", HookKind.BEFORE_SHELL),
            ("guard-confirm", HookKind.BEFORE_SHELL),
            ("guard-ownership", HookKind.BEFORE_WRITE),
            ("format-edited", HookKind.AFTER_WRITE),
            ("check-touched", HookKind.AGENT_STOP),
            ("sync-branches", HookKind.SESSION_START),
            ("guard-role", HookKind.BEFORE_TOOL),
            ("notify", HookKind.NOTIFICATION),
        ],
    )
    def test_each_hook_name_has_its_kind(self, name: str, kind: HookKind) -> None:
        assert HookEvent.model_validate({"name": name, "tool": "codex", "cwd": "/w"}).kind == kind

    def test_a_guard_confirm_event_is_accepted(self) -> None:
        event = HookEvent.model_validate({"name": "guard-confirm", "tool": "codex", "cwd": "/w"})

        assert event.name == HookName.GUARD_CONFIRM
        assert event.kind == HookKind.BEFORE_SHELL

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookEvent.model_validate({"name": "check-touched", "tool": "codex", "cwd": "/w", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="codex", cwd="/w")

        with pytest.raises(ValidationError):
            event.tool = "other"

    def test_round_trip(self) -> None:
        event = HookEvent(
            name=HookName.FORMAT_EDITED,
            tool="codex",
            cwd="/w",
            paths=["a.py"],
            agent_id="a1",
            mode=HookMode.CI,
            command="ls",
            tool_name="Bash",
        )

        assert HookEvent.model_validate(event.model_dump(by_alias=True)) == event
        assert HookEvent.model_validate_json(event.model_dump_json()) == event
