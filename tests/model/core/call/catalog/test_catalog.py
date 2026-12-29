from __future__ import annotations

# Standard library imports
from typing import Dict, Mapping, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.call.catalog.catalog import RetryPolicyCatalog
from hscaffold.model.core.call.catalog.exception import (
    SEInvalidRetryPolicyCatalogException,
    SERetryPolicyCatalogInvalidEntry,
    SERetryPolicyCatalogInvalidKey,
    SERetryPolicyCatalogInvalidPolicies,
    SERetryPolicyCatalogMissingDefault,
)
from hscaffold.model.core.call.policy.exception import SERetryPolicyInvalidAttempts
from hscaffold.model.core.call.policy.policy import RetryPolicy

AGENT: Dict[str, JsonValue] = {
    "attempts": 2,
    "wait-s": 0.0,
    "factor": 1.0,
    "wait-s-max": 0.0,
    "retried": ["SEAgentOutputUnreadable"],
}
HTTP: Dict[str, JsonValue] = {
    "attempts": 4,
    "wait-s": 1.0,
    "factor": 2.0,
    "wait-s-max": 60.0,
    "retried": ["SEGitHostRateLimitedError"],
}
DRAWER: Dict[str, JsonValue] = {**AGENT, "attempts": 3}
GITHUB: Dict[str, JsonValue] = {**HTTP, "attempts": 5}
DEFAULTS: Dict[str, JsonValue] = {"agent.default": AGENT, "http.default": HTTP}
NAMED: Dict[str, JsonValue] = {**DEFAULTS, "agent.screen-drawer": DRAWER, "http.github": GITHUB}


def a_catalog(policies: Union[JsonValue, Mapping[str, Union[JsonValue, RetryPolicy]]]) -> RetryPolicyCatalog:
    return RetryPolicyCatalog.model_validate({"policies": policies})


class TestRetryPolicyCatalog:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError, match="policies"):
            RetryPolicyCatalog.model_validate({})
        assert RetryPolicyCatalog.SECTION == "call-retry"
        assert RetryPolicyCatalog.DEFAULT_KEYS == ("agent.default", "http.default")

    def test_full_valid_construction(self) -> None:
        catalog = a_catalog(NAMED)
        assert list(catalog.policies) == ["agent.default", "http.default", "agent.screen-drawer", "http.github"]
        assert all(isinstance(policy, RetryPolicy) for policy in catalog.policies.values())
        assert catalog.policies["http.default"].max_wait_s == 60.0
        assert catalog.policies["agent.screen-drawer"].attempts == 3

    def test_an_entry_already_built_is_accepted(self) -> None:
        policy = RetryPolicy.model_validate(DRAWER)
        policies: Dict[str, Union[JsonValue, RetryPolicy]] = {**DEFAULTS, "agent.screen-drawer": policy}
        assert a_catalog(policies).policies["agent.screen-drawer"] == policy

    def test_none_becomes_the_default(self) -> None:
        empty: Dict[str, JsonValue] = {
            "attempts": None,
            "wait-s": None,
            "factor": None,
            "wait-s-max": None,
            "retried": None,
        }
        assert a_catalog({**DEFAULTS, "agent.screen-drawer": empty}).policies["agent.screen-drawer"] == RetryPolicy()

    @pytest.mark.parametrize(
        ("policies", "expected"),
        [
            (None, SERetryPolicyCatalogInvalidPolicies),
            ({}, SERetryPolicyCatalogInvalidPolicies),
            ([], SERetryPolicyCatalogInvalidPolicies),
            ("agent.default", SERetryPolicyCatalogInvalidPolicies),
            (5, SERetryPolicyCatalogInvalidPolicies),
            ({**DEFAULTS, "agent": AGENT}, SERetryPolicyCatalogInvalidKey),
            ({**DEFAULTS, "ftp.x": AGENT}, SERetryPolicyCatalogInvalidKey),
            ({**DEFAULTS, "http.Bad_Name": HTTP}, SERetryPolicyCatalogInvalidKey),
            ({**DEFAULTS, "http.github": {**HTTP, "attempts": 0}}, SERetryPolicyCatalogInvalidEntry),
            ({**DEFAULTS, "http.github": {**HTTP, "colour": "red"}}, SERetryPolicyCatalogInvalidEntry),
            ({**DEFAULTS, "http.github": 5}, SERetryPolicyCatalogInvalidEntry),
            ({"http.default": HTTP}, SERetryPolicyCatalogMissingDefault),
            ({"agent.default": AGENT}, SERetryPolicyCatalogMissingDefault),
        ],
    )
    def test_rejects_bad_values(
        self, policies: JsonValue, expected: Type[SEInvalidRetryPolicyCatalogException]
    ) -> None:
        with pytest.raises(expected):
            a_catalog(policies)

    @pytest.mark.parametrize("key", ["agent", "ftp.x", "http.Bad_Name"])
    def test_a_refused_key_is_named(self, key: str) -> None:
        with pytest.raises(SERetryPolicyCatalogInvalidKey) as caught:
            a_catalog({**DEFAULTS, key: AGENT})
        assert f"call-retry.{key}" in caught.value.cause

    @pytest.mark.parametrize(
        ("entry", "chained"),
        [
            ({**HTTP, "attempts": 0}, SERetryPolicyInvalidAttempts),
            ({**HTTP, "colour": "red"}, ValidationError),
        ],
    )
    def test_a_refused_entry_is_named_and_keeps_its_cause(
        self, entry: Dict[str, JsonValue], chained: Type[Exception]
    ) -> None:
        with pytest.raises(SERetryPolicyCatalogInvalidEntry) as caught:
            a_catalog({**DEFAULTS, "http.github": entry})
        assert caught.value.cause.startswith("Invalid call-retry.http.github")
        assert isinstance(caught.value.__cause__, chained)

    @pytest.mark.parametrize(
        ("present", "missing"), [("http.default", "agent.default"), ("agent.default", "http.default")]
    )
    def test_a_missing_family_default_is_named(self, present: str, missing: str) -> None:
        with pytest.raises(SERetryPolicyCatalogMissingDefault) as caught:
            a_catalog({present: AGENT})
        assert missing in caught.value.cause

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            RetryPolicyCatalog.model_validate({"policies": DEFAULTS, "version": "1"})

    def test_round_trip(self) -> None:
        catalog = a_catalog(NAMED)
        assert RetryPolicyCatalog.model_validate(catalog.model_dump()) == catalog
        assert RetryPolicyCatalog.model_validate_json(catalog.model_dump_json()) == catalog

    @pytest.mark.parametrize("key", ["agent.screen-drawer", "http.github", "agent.default", "http.default"])
    def test_a_named_key_gives_its_entry(self, key: str) -> None:
        catalog = a_catalog(NAMED)
        assert catalog.policy(key) == catalog.policies[key]

    @pytest.mark.parametrize(("key", "default"), [("agent.reviewer", "agent.default"), ("http.trello", "http.default")])
    def test_an_unnamed_key_gives_the_default_of_its_family(self, key: str, default: str) -> None:
        catalog = a_catalog(NAMED)
        assert catalog.policy(key) == catalog.policies[default]

    @pytest.mark.parametrize("key", ["agent", "ftp.x", "http.Bad_Name", ""])
    def test_a_key_of_no_family_is_refused(self, key: str) -> None:
        with pytest.raises(SERetryPolicyCatalogInvalidKey):
            a_catalog(DEFAULTS).policy(key)
