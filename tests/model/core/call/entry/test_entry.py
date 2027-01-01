from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.call.entry.entry import RetryPolicyEntry
from hscaffold.model.core.call.entry.exception import (
    SEInvalidRetryPolicyEntryException,
    SERetryPolicyEntryInvalidKey,
    SERetryPolicyEntryInvalidPolicy,
)
from hscaffold.model.core.call.policy.exception import SERetryPolicyInvalidAttempts
from hscaffold.model.core.call.policy.policy import RetryPolicy

POLICY: Dict[str, JsonValue] = {
    "attempts": 4,
    "wait-s": 1.0,
    "factor": 2.0,
    "wait-s-max": 60.0,
    "retried": ["SEGitHostRateLimitedError"],
}


class TestRetryPolicyEntry:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as caught:
            RetryPolicyEntry.model_validate({})
        assert {error["loc"] for error in caught.value.errors()} == {("key",), ("policy",)}

    def test_full_valid_construction(self) -> None:
        entry = RetryPolicyEntry.model_validate({"key": "http.github", "policy": POLICY})
        assert entry.key == "http.github"
        assert entry.policy == RetryPolicy.model_validate(POLICY)

    def test_a_policy_already_built_is_kept(self) -> None:
        policy = RetryPolicy.model_validate(POLICY)
        assert RetryPolicyEntry(key="http.github", policy=policy).policy == policy

    def test_a_key_is_stripped(self) -> None:
        entry = RetryPolicyEntry.model_validate({"key": "  agent.default ", "policy": POLICY})
        assert entry.key == "agent.default"

    @pytest.mark.parametrize(
        ("field", "expected"),
        [("key", SERetryPolicyEntryInvalidKey), ("policy", SERetryPolicyEntryInvalidPolicy)],
    )
    def test_none_becomes_the_default(self, field: str, expected: Type[SEInvalidRetryPolicyEntryException]) -> None:
        with pytest.raises(expected):
            RetryPolicyEntry.model_validate({"key": "http.github", "policy": POLICY, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "expected"),
        [
            ("key", "", SERetryPolicyEntryInvalidKey),
            ("key", "   ", SERetryPolicyEntryInvalidKey),
            ("key", 5, SERetryPolicyEntryInvalidKey),
            ("key", True, SERetryPolicyEntryInvalidKey),
            ("policy", 5, SERetryPolicyEntryInvalidPolicy),
            ("policy", "http.github", SERetryPolicyEntryInvalidPolicy),
            ("policy", [], SERetryPolicyEntryInvalidPolicy),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, expected: Type[SEInvalidRetryPolicyEntryException]
    ) -> None:
        with pytest.raises(expected):
            RetryPolicyEntry.model_validate({"key": "http.github", "policy": POLICY, field: value})

    def test_a_refused_policy_keeps_its_own_exception(self) -> None:
        with pytest.raises(SERetryPolicyInvalidAttempts):
            RetryPolicyEntry.model_validate({"key": "http.github", "policy": {**POLICY, "attempts": 0}})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            RetryPolicyEntry.model_validate({"key": "http.github", "policy": POLICY, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = RetryPolicyEntry.model_validate({"key": "http.github", "policy": POLICY})
        assert RetryPolicyEntry.model_validate(entry.model_dump()) == entry
        assert RetryPolicyEntry.model_validate_json(entry.model_dump_json()) == entry
