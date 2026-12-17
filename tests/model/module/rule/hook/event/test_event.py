from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.model.module.rule.hook.event.exception import (
    SEHookEventInvalidAgentId,
    SEHookEventInvalidCwd,
    SEHookEventInvalidName,
    SEHookEventInvalidPaths,
    SEHookEventInvalidTool,
)


class TestHookEvent:
    def test_defaults(self) -> None:
        event = HookEvent(name=HookName.FORMAT_EDITED, tool="claude-code", cwd="/work/project")

        assert event.name == HookName.FORMAT_EDITED
        assert event.tool == "claude-code"
        assert event.cwd == "/work/project"
        assert event.paths == []
        assert event.agent_id is None

    def test_full_valid_construction(self) -> None:
        event = HookEvent.model_validate(
            {
                "name": "check-touched",
                "tool": "  codex  ",
                "cwd": "  /work/project  ",
                "paths": ["src/a.py", "docs/b.md"],
                "agent_id": "worker-1",
            }
        )

        assert event.name == HookName.CHECK_TOUCHED
        assert event.tool == "codex"
        assert event.cwd == "/work/project"
        assert event.paths == ["src/a.py", "docs/b.md"]
        assert event.agent_id == "worker-1"

    def test_the_keys_are_kebab_case_and_the_snake_case_names_are_accepted(self) -> None:
        base: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w"}
        by_alias = HookEvent.model_validate({**base, "agent-id": "a1"})
        by_name = HookEvent.model_validate({**base, "agent_id": "a1"})

        assert by_alias == by_name
        assert by_alias.model_dump(by_alias=True)["agent-id"] == "a1"

    @pytest.mark.parametrize("key", ["paths", "agent_id"])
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
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "check-touched", "tool": "codex", "cwd": "/w"}
        data[field] = value

        with pytest.raises(exception):
            HookEvent.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookEvent.model_validate({"name": "check-touched", "tool": "codex", "cwd": "/w", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        event = HookEvent(name=HookName.CHECK_TOUCHED, tool="codex", cwd="/w")

        with pytest.raises(ValidationError):
            event.tool = "other"

    def test_round_trip(self) -> None:
        event = HookEvent(name=HookName.FORMAT_EDITED, tool="codex", cwd="/w", paths=["a.py"], agent_id="a1")

        assert HookEvent.model_validate(event.model_dump(by_alias=True)) == event
        assert HookEvent.model_validate_json(event.model_dump_json()) == event
