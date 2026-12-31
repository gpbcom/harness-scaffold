from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind

CAPABILITIES = [
    ("INSTRUCTIONS", "instructions"),
    ("AGENTS", "agents"),
    ("SKILLS", "skills"),
    ("COMMANDS", "commands"),
    ("HOOKS", "hooks"),
    ("PERMISSIONS", "permissions"),
    ("HEADLESS", "headless"),
    ("TIERS", "tiers"),
    ("TOOL_LIMITS", "tool-limits"),
    ("STRUCTURED_OUTPUT", "structured-output"),
    ("REASONING_LEVELS", "reasoning-levels"),
    ("TURN_LIMIT", "turn-limit"),
    ("SKILL_INVOCATION", "skill-invocation"),
    ("PLUGIN_BUNDLE", "plugin-bundle"),
    ("MCP_CLIENT", "mcp-client"),
    ("NOTIFY", "notify"),
    ("SCHEDULED_RUN", "scheduled-run"),
    ("CONVERSATION", "conversation"),
    ("RATE_LIMIT_ANSWER", "rate-limit-answer"),
]
KINDS = [
    ("INSTRUCTIONS", "instructions"),
    ("AGENT", "agent"),
    ("SKILL", "skill"),
    ("COMMAND", "command"),
    ("HOOK", "hook"),
    ("PERMISSIONS", "permissions"),
    ("RULE", "rule"),
    ("CI", "ci"),
    ("SKELETON", "skeleton"),
]


class TestEnums:
    @pytest.mark.parametrize(("name", "value"), CAPABILITIES)
    def test_each_adapter_capability_has_its_value(self, name: str, value: str) -> None:
        assert AdapterCapability[name].value == value
        assert AdapterCapability(value) is AdapterCapability[name]

    @pytest.mark.parametrize(("name", "value"), KINDS)
    def test_each_file_kind_has_its_value(self, name: str, value: str) -> None:
        assert FileKind[name].value == value
        assert FileKind(value) is FileKind[name]

    def test_the_enums_hold_exactly_the_pinned_members(self) -> None:
        assert len(AdapterCapability) == len(CAPABILITIES)
        assert len(FileKind) == len(KINDS)

    def test_rate_limit_answer_is_the_last_adapter_capability(self) -> None:
        assert list(AdapterCapability)[-1] is AdapterCapability.RATE_LIMIT_ANSWER

    @pytest.mark.parametrize("enum", [AdapterCapability, FileKind])
    def test_no_value_holds_an_underscore(self, enum: Type[Enum]) -> None:
        assert all("_" not in member.value for member in enum)

    @pytest.mark.parametrize("enum", [AdapterCapability, FileKind])
    def test_every_value_maps_to_one_member(self, enum: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert len(enum.__members__) == len(values)

    @pytest.mark.parametrize("enum", [AdapterCapability, FileKind])
    def test_an_unknown_value_is_refused(self, enum: Type[Enum]) -> None:
        with pytest.raises(ValueError, match="storage-engine"):
            enum("storage-engine")
