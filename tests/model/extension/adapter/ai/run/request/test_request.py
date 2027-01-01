from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.exception import (
    SEAgentRequestInvalidAgentKind,
    SEAgentRequestInvalidMaxTurns,
    SEAgentRequestInvalidPrompt,
    SEAgentRequestInvalidReasoning,
    SEAgentRequestInvalidSettingsFile,
    SEAgentRequestInvalidTaskId,
    SEAgentRequestInvalidTier,
    SEAgentRequestInvalidTimeout,
    SEAgentRequestInvalidTools,
    SEAgentRequestInvalidWorktree,
    SEInvalidAgentRequestException,
)
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel


def valid() -> Dict[str, JsonValue]:
    return {"task_id": "K01", "tier": "mid", "prompt": "Do it.", "worktree": "/work/k01", "timeout_s": 60}


class TestAgentRequest:
    def test_defaults(self) -> None:
        request = AgentRequest.model_validate(valid())

        assert request.tools == []
        assert request.tier is AgentTier.MID
        assert AgentRequest.TIMEOUT_S_MIN == 1
        assert AgentRequest.TURNS_MIN == 1
        assert request.agent_kind is None
        assert request.reasoning is None
        assert request.max_turns is None
        assert request.settings_file is None
        assert request.sandbox is None

    def test_full_valid_construction(self) -> None:
        request = AgentRequest(
            task_id="  K01 ",
            tier=AgentTier.STRONG,
            prompt="  Write the tests.\n",
            tools=[AgentTool.READ, AgentTool.EDIT],
            worktree=" /work/k01 ",
            timeout_s=900,
            reasoning=ReasoningLevel.HIGH,
            max_turns=30,
            agent_kind=AgentKind.IMPLEMENTER,
            settings_file=" .claude/ci/settings.json ",
        )

        assert request.task_id == "K01"
        assert request.tier is AgentTier.STRONG
        assert request.prompt == "Write the tests."
        assert request.tools == [AgentTool.READ, AgentTool.EDIT]
        assert request.worktree == "/work/k01"
        assert request.timeout_s == 900
        assert request.reasoning is ReasoningLevel.HIGH
        assert request.max_turns == 30
        assert request.agent_kind is AgentKind.IMPLEMENTER
        assert request.settings_file == ".claude/ci/settings.json"

    def test_none_becomes_the_default(self) -> None:
        data = {
            **valid(),
            "tools": None,
            "reasoning": None,
            "max_turns": None,
            "agent_kind": None,
            "settings_file": None,
            "sandbox": None,
        }
        request = AgentRequest.model_validate(data)

        assert request.tools == []
        assert request.reasoning is None
        assert request.max_turns is None
        assert request.agent_kind is None
        assert request.settings_file is None
        assert request.sandbox is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task_id", "", SEAgentRequestInvalidTaskId),
            ("task_id", "   ", SEAgentRequestInvalidTaskId),
            ("task_id", 5, SEAgentRequestInvalidTaskId),
            ("prompt", "", SEAgentRequestInvalidPrompt),
            ("prompt", " \n ", SEAgentRequestInvalidPrompt),
            ("prompt", None, SEAgentRequestInvalidPrompt),
            ("worktree", "", SEAgentRequestInvalidWorktree),
            ("worktree", "  ", SEAgentRequestInvalidWorktree),
            ("worktree", ["/work"], SEAgentRequestInvalidWorktree),
            ("tier", "huge", SEAgentRequestInvalidTier),
            ("tier", "", SEAgentRequestInvalidTier),
            ("tier", 1, SEAgentRequestInvalidTier),
            ("tools", ["read", "read"], SEAgentRequestInvalidTools),
            ("tools", ["edit", "edit"], SEAgentRequestInvalidTools),
            ("tools", ["browse"], SEAgentRequestInvalidTools),
            ("tools", "read", SEAgentRequestInvalidTools),
            ("timeout_s", True, SEAgentRequestInvalidTimeout),
            ("timeout_s", 0, SEAgentRequestInvalidTimeout),
            ("timeout_s", -1, SEAgentRequestInvalidTimeout),
            ("timeout_s", "10", SEAgentRequestInvalidTimeout),
            ("reasoning", "extreme", SEAgentRequestInvalidReasoning),
            ("reasoning", "", SEAgentRequestInvalidReasoning),
            ("reasoning", 1, SEAgentRequestInvalidReasoning),
            ("max_turns", 0, SEAgentRequestInvalidMaxTurns),
            ("max_turns", -1, SEAgentRequestInvalidMaxTurns),
            ("max_turns", True, SEAgentRequestInvalidMaxTurns),
            ("max_turns", 2.5, SEAgentRequestInvalidMaxTurns),
            ("max_turns", "10", SEAgentRequestInvalidMaxTurns),
            ("settings_file", "", SEAgentRequestInvalidSettingsFile),
            ("settings_file", "   ", SEAgentRequestInvalidSettingsFile),
            ("settings_file", 5, SEAgentRequestInvalidSettingsFile),
            ("settings_file", True, SEAgentRequestInvalidSettingsFile),
            ("settings_file", False, SEAgentRequestInvalidSettingsFile),
            ("settings_file", ["ci.json"], SEAgentRequestInvalidSettingsFile),
            ("agent_kind", True, SEAgentRequestInvalidAgentKind),
            ("agent_kind", False, SEAgentRequestInvalidAgentKind),
            ("agent_kind", "wizard", SEAgentRequestInvalidAgentKind),
            ("agent_kind", "", SEAgentRequestInvalidAgentKind),
            ("agent_kind", "IMPLEMENTER", SEAgentRequestInvalidAgentKind),
            ("agent_kind", 1, SEAgentRequestInvalidAgentKind),
            ("agent_kind", ["planner"], SEAgentRequestInvalidAgentKind),
            ("agent_kind", {"kind": "planner"}, SEAgentRequestInvalidAgentKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = {**valid(), field: value}

        with pytest.raises(exception):
            AgentRequest.model_validate(data)

    def test_a_tool_given_twice_as_member_and_value_is_refused(self) -> None:
        with pytest.raises(SEAgentRequestInvalidTools):
            AgentRequest.model_validate(
                {**valid(), "tools": [AgentTool.EDIT, "edit"]},
            )

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentRequestInvalidAgentKind,
            SEAgentRequestInvalidMaxTurns,
            SEAgentRequestInvalidPrompt,
            SEAgentRequestInvalidReasoning,
            SEAgentRequestInvalidSettingsFile,
            SEAgentRequestInvalidTaskId,
            SEAgentRequestInvalidTier,
            SEAgentRequestInvalidTimeout,
            SEAgentRequestInvalidTools,
            SEAgentRequestInvalidWorktree,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentRequestException)
        assert issubclass(SEInvalidAgentRequestException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AgentRequest.model_validate({**valid(), "colour": "red"})

    @pytest.mark.parametrize("field", ["task_id", "tier", "prompt", "worktree", "timeout_s"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data = valid()
        del data[field]

        with pytest.raises(ValidationError):
            AgentRequest.model_validate(data)

    def test_the_smallest_timeout_is_accepted(self) -> None:
        data = {**valid(), "timeout_s": AgentRequest.TIMEOUT_S_MIN}

        assert AgentRequest.model_validate(data).timeout_s == 1

    @pytest.mark.parametrize("tier", ["strong", "mid", "light"])
    def test_an_enum_value_string_is_accepted_for_the_tier(self, tier: str) -> None:
        assert AgentRequest.model_validate({**valid(), "tier": tier}).tier is AgentTier(tier)

    def test_an_enum_value_string_is_accepted_for_the_tools(self) -> None:
        request = AgentRequest.model_validate({**valid(), "tools": ["shell", "search"]})

        assert request.tools == [AgentTool.SHELL, AgentTool.SEARCH]

    def test_a_request_without_reasoning_and_turns_equals_one_with_them_unset(self) -> None:
        assert AgentRequest.model_validate(valid()) == AgentRequest.model_validate(
            {**valid(), "reasoning": None, "max_turns": None}
        )

    @pytest.mark.parametrize("level", [*ReasoningLevel, *(level.value for level in ReasoningLevel)])
    def test_a_reasoning_level_member_or_value_is_accepted(self, level: ReasoningLevel) -> None:
        request = AgentRequest.model_validate({**valid(), "reasoning": level})

        assert request.reasoning is ReasoningLevel(level)

    @pytest.mark.parametrize("turns", [1, 2, 100])
    def test_a_turn_limit_of_one_or_more_is_accepted(self, turns: int) -> None:
        assert AgentRequest.model_validate({**valid(), "max_turns": turns}).max_turns == turns

    @pytest.mark.parametrize("kind", [*AgentKind, *(kind.value for kind in AgentKind)])
    def test_an_agent_kind_member_or_value_is_accepted(self, kind: str) -> None:
        request = AgentRequest.model_validate({**valid(), "agent_kind": kind})

        assert request.agent_kind is AgentKind(kind)

    def test_the_refusal_of_an_agent_kind_names_the_value(self) -> None:
        with pytest.raises(SEAgentRequestInvalidAgentKind, match="Invalid agent_kind: 'wizard'"):
            AgentRequest.model_validate({**valid(), "agent_kind": "wizard"})

    def test_the_model_is_frozen(self) -> None:
        request = AgentRequest.model_validate(valid())

        with pytest.raises(ValidationError):
            request.prompt = "Other."

    def test_round_trip(self) -> None:
        request = AgentRequest.model_validate(
            {
                **valid(),
                "tools": ["read", "write"],
                "reasoning": "low",
                "max_turns": 5,
                "agent_kind": "reviewer",
                "settings_file": ".claude/ci/settings.json",
            }
        )

        assert request.settings_file == ".claude/ci/settings.json"
        assert AgentRequest.model_validate(request.model_dump()) == request
        assert AgentRequest.model_validate_json(request.model_dump_json()) == request
