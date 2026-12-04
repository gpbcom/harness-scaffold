from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.agent_runs.enums import AgentTier, AgentTool
from hscaffold.models.agent_runs.requests.exceptions import (
    SEAgentRequestInvalidPrompt,
    SEAgentRequestInvalidTaskId,
    SEAgentRequestInvalidTier,
    SEAgentRequestInvalidTimeout,
    SEAgentRequestInvalidTools,
    SEAgentRequestInvalidWorktree,
    SEInvalidAgentRequestException,
)
from hscaffold.models.agent_runs.requests.request import AgentRequest


def valid() -> Dict[str, JsonValue]:
    return {"task_id": "K01", "tier": "mid", "prompt": "Do it.", "worktree": "/work/k01", "timeout_s": 60}


class TestAgentRequest:
    def test_defaults(self) -> None:
        request = AgentRequest.model_validate(valid())

        assert request.tools == []
        assert request.tier is AgentTier.MID
        assert AgentRequest.TIMEOUT_S_MIN == 1

    def test_full_valid_construction(self) -> None:
        request = AgentRequest(
            task_id="  K01 ",
            tier=AgentTier.STRONG,
            prompt="  Write the tests.\n",
            tools=[AgentTool.READ, AgentTool.EDIT],
            worktree=" /work/k01 ",
            timeout_s=900,
        )

        assert request.task_id == "K01"
        assert request.tier is AgentTier.STRONG
        assert request.prompt == "Write the tests."
        assert request.tools == [AgentTool.READ, AgentTool.EDIT]
        assert request.worktree == "/work/k01"
        assert request.timeout_s == 900

    def test_none_becomes_the_default(self) -> None:
        data = {**valid(), "tools": None}

        assert AgentRequest.model_validate(data).tools == []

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
            SEAgentRequestInvalidPrompt,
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

    def test_the_model_is_frozen(self) -> None:
        request = AgentRequest.model_validate(valid())

        with pytest.raises(ValidationError):
            request.prompt = "Other."

    def test_round_trip(self) -> None:
        request = AgentRequest.model_validate({**valid(), "tools": ["read", "write"]})

        assert AgentRequest.model_validate(request.model_dump()) == request
        assert AgentRequest.model_validate_json(request.model_dump_json()) == request
