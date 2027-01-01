from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.exception import (
    SEAgentRequestInvalidSandbox,
    SEInvalidAgentRequestException,
)
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.sandbox.exception import SEInvalidSandboxPolicyException
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy


class TestAgentRequestSandbox:
    def test_a_request_without_a_sandbox_has_none(self) -> None:
        data: Dict[str, JsonValue] = {
            "task_id": "K01",
            "tier": "mid",
            "prompt": "Do it.",
            "worktree": "/work/k01",
            "timeout_s": 60,
        }

        assert AgentRequest.model_validate(data).sandbox is None
        assert AgentRequest.model_validate({**data, "sandbox": None}).sandbox is None

    def test_a_sandbox_policy_is_kept(self) -> None:
        policy = SandboxPolicy(hosts=["pypi.org"], required=True)
        request = AgentRequest(
            task_id="K01", tier=AgentTier.MID, prompt="Do it.", worktree="/work/k01", timeout_s=60, sandbox=policy
        )

        assert request.sandbox == policy

    def test_a_mapping_is_validated_into_a_sandbox_policy(self) -> None:
        request = AgentRequest.model_validate(
            {
                "task_id": "K01",
                "tier": "mid",
                "prompt": "Do it.",
                "worktree": "/work/k01",
                "timeout_s": 60,
                "sandbox": {"hosts": ["PyPI.org", "github.com"]},
            }
        )

        assert request.sandbox == SandboxPolicy(hosts=["github.com", "pypi.org"])

    @pytest.mark.parametrize(
        ("value", "cause"),
        [
            ({"hosts": "pypi.org"}, SEInvalidSandboxPolicyException),
            ({"hosts": ["https://pypi.org"]}, SEInvalidSandboxPolicyException),
            ({"required": 1}, SEInvalidSandboxPolicyException),
            ({"colour": "red"}, ValidationError),
        ],
    )
    def test_a_bad_mapping_is_refused_with_its_cause(self, value: JsonValue, cause: Type[Exception]) -> None:
        with pytest.raises(SEAgentRequestInvalidSandbox) as raised:
            AgentRequest.model_validate(
                {
                    "task_id": "K01",
                    "tier": "mid",
                    "prompt": "Do it.",
                    "worktree": "/work/k01",
                    "timeout_s": 60,
                    "sandbox": value,
                }
            )

        assert isinstance(raised.value.__cause__, cause)

    @pytest.mark.parametrize("value", ["pypi.org", "", 5, True, False, ["pypi.org"]])
    def test_a_value_that_is_no_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEAgentRequestInvalidSandbox, match="Invalid sandbox"):
            AgentRequest.model_validate(
                {
                    "task_id": "K01",
                    "tier": "mid",
                    "prompt": "Do it.",
                    "worktree": "/work/k01",
                    "timeout_s": 60,
                    "sandbox": value,
                }
            )

    def test_the_refusal_is_an_invalid_request(self) -> None:
        assert issubclass(SEAgentRequestInvalidSandbox, SEInvalidAgentRequestException)

    def test_a_request_with_a_sandbox_round_trips(self) -> None:
        request = AgentRequest.model_validate(
            {
                "task_id": "K01",
                "tier": "mid",
                "prompt": "Do it.",
                "worktree": "/work/k01",
                "timeout_s": 60,
                "sandbox": {"hosts": ["pypi.org"], "required": True},
            }
        )

        assert AgentRequest.model_validate(request.model_dump()) == request
        assert AgentRequest.model_validate_json(request.model_dump_json()) == request
