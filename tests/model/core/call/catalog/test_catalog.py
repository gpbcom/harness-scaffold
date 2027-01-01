from __future__ import annotations

# Standard library imports
from json import dumps
from typing import Dict, List, Mapping, Type, Union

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
from hscaffold.model.core.call.entry.entry import RetryPolicyEntry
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


def a_catalog(
    policies: Union[JsonValue, Mapping[str, Union[JsonValue, RetryPolicy]], List[RetryPolicyEntry]],
) -> RetryPolicyCatalog:
    return RetryPolicyCatalog.model_validate({"policies": policies})


class TestRetryPolicyCatalog:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError, match="policies"):
            RetryPolicyCatalog.model_validate({})
        assert RetryPolicyCatalog.SECTION == "call-retry"
        assert RetryPolicyCatalog.DEFAULT_KEYS == ("agent.default", "http.default")

    def test_full_valid_construction(self) -> None:
        catalog = a_catalog(NAMED)
        assert catalog.keys() == ["agent.default", "http.default", "agent.screen-drawer", "http.github"]
        assert all(isinstance(entry, RetryPolicyEntry) for entry in catalog.policies)
        assert all(isinstance(entry.policy, RetryPolicy) for entry in catalog.policies)
        assert catalog.policy("http.default").max_wait_s == 60.0
        assert catalog.policy("agent.screen-drawer").attempts == 3

    def test_an_entry_already_built_is_accepted(self) -> None:
        policy = RetryPolicy.model_validate(DRAWER)
        policies: Dict[str, Union[JsonValue, RetryPolicy]] = {**DEFAULTS, "agent.screen-drawer": policy}
        assert a_catalog(policies).policy("agent.screen-drawer") == policy

    def test_a_list_of_entries_is_taken(self) -> None:
        entries = [RetryPolicyEntry(key=key, policy=RetryPolicy.model_validate(entry)) for key, entry in NAMED.items()]
        catalog = a_catalog(entries)
        assert catalog.policies == entries
        assert catalog == a_catalog(NAMED)

    def test_a_list_of_entry_mappings_is_taken(self) -> None:
        entries: List[JsonValue] = [{"key": key, "policy": entry} for key, entry in NAMED.items()]
        assert a_catalog(entries) == a_catalog(NAMED)

    def test_a_key_given_twice_in_a_list_is_refused(self) -> None:
        entries: List[JsonValue] = [{"key": key, "policy": entry} for key, entry in DEFAULTS.items()]
        repeated: List[JsonValue] = [*entries, {"key": "http.default", "policy": GITHUB}]
        with pytest.raises(SERetryPolicyCatalogInvalidPolicies) as caught:
            a_catalog(repeated)
        assert caught.value.cause == "Invalid call-retry: http.default is given twice."
        assert caught.value.action == "Must hold each key once."

    def test_the_dump_gives_back_the_mapping_read_in_its_order(self) -> None:
        dump = a_catalog(NAMED).model_dump(mode="json", by_alias=True)
        assert dumps(dump) == dumps({"policies": NAMED})

    def test_none_becomes_the_default(self) -> None:
        empty: Dict[str, JsonValue] = {
            "attempts": None,
            "wait-s": None,
            "factor": None,
            "wait-s-max": None,
            "retried": None,
        }
        assert a_catalog({**DEFAULTS, "agent.screen-drawer": empty}).policy("agent.screen-drawer") == RetryPolicy()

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
        assert catalog.policy(key) == RetryPolicy.model_validate(NAMED[key])

    @pytest.mark.parametrize(("key", "default"), [("agent.reviewer", "agent.default"), ("http.trello", "http.default")])
    def test_an_unnamed_key_gives_the_default_of_its_family(self, key: str, default: str) -> None:
        catalog = a_catalog(NAMED)
        assert catalog.policy(key) == RetryPolicy.model_validate(DEFAULTS[default])

    @pytest.mark.parametrize("key", ["agent", "ftp.x", "http.Bad_Name", ""])
    def test_a_key_of_no_family_is_refused(self, key: str) -> None:
        with pytest.raises(SERetryPolicyCatalogInvalidKey):
            a_catalog(DEFAULTS).policy(key)
