from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.privacy.exception import (
    SEInvalidMockupPrivacyException,
    SEMockupPrivacyInvalidFictionalPhonePrefixes,
    SEMockupPrivacyInvalidReservedDomains,
    SEMockupPrivacyInvalidReservedTlds,
)
from hscaffold.model.module.spec.mockup.privacy.privacy import MockupPrivacy

VALID: Dict[str, JsonValue] = {
    "reserved-domains": ["example.com", "example.org", "example.net"],
    "reserved-tlds": ["test", "invalid"],
    "fictional-phone-prefixes": ["555", "0199"],
}


def a_privacy(**changes: JsonValue) -> MockupPrivacy:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return MockupPrivacy.model_validate(data)


class TestMockupPrivacy:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "fictional-phone-prefixes"}

        assert MockupPrivacy.model_validate(values).fictional_phone_prefixes == []

    @pytest.mark.parametrize("field", ["reserved-domains", "reserved-tlds"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}

        with pytest.raises(ValidationError):
            MockupPrivacy.model_validate(values)

    def test_full_valid_construction(self) -> None:
        privacy = MockupPrivacy(
            reserved_domains=["example.com"],
            reserved_tlds=["test"],
            fictional_phone_prefixes=["555"],
        )

        assert privacy.reserved_domains == ["example.com"]
        assert privacy.reserved_tlds == ["test"]
        assert privacy.fictional_phone_prefixes == ["555"]

    def test_the_kebab_case_keys_are_read(self) -> None:
        privacy = a_privacy()

        assert privacy.reserved_domains == ["example.com", "example.org", "example.net"]
        assert privacy.reserved_tlds == ["test", "invalid"]
        assert privacy.fictional_phone_prefixes == ["555", "0199"]

    def test_none_becomes_the_default(self) -> None:
        assert a_privacy(**{"fictional-phone-prefixes": None}).fictional_phone_prefixes == []

    @pytest.mark.parametrize("field", ["reserved-domains", "reserved-tlds"])
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidMockupPrivacyException):
            a_privacy(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("reserved-domains", [], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", [""], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", ["   "], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", ["example"], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", ["exa_mple.com"], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", ["example..com"], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", ["exam ple.com"], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", [3], SEMockupPrivacyInvalidReservedDomains),
            ("reserved-domains", "example.com", SEMockupPrivacyInvalidReservedDomains),
            ("reserved-tlds", [], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", [""], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", ["   "], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", [".test"], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", ["a.test"], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", ["te_st"], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", [3], SEMockupPrivacyInvalidReservedTlds),
            ("reserved-tlds", "test", SEMockupPrivacyInvalidReservedTlds),
            ("fictional-phone-prefixes", [""], SEMockupPrivacyInvalidFictionalPhonePrefixes),
            ("fictional-phone-prefixes", ["   "], SEMockupPrivacyInvalidFictionalPhonePrefixes),
            ("fictional-phone-prefixes", ["5a5"], SEMockupPrivacyInvalidFictionalPhonePrefixes),
            ("fictional-phone-prefixes", ["+555"], SEMockupPrivacyInvalidFictionalPhonePrefixes),
            ("fictional-phone-prefixes", [555], SEMockupPrivacyInvalidFictionalPhonePrefixes),
            ("fictional-phone-prefixes", "555", SEMockupPrivacyInvalidFictionalPhonePrefixes),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_privacy(**{field: bad})

    def test_domains_and_tlds_are_stripped_and_lower_cased(self) -> None:
        changes: Dict[str, JsonValue] = {"reserved-domains": [" Example.COM "], "reserved-tlds": [" TEST "]}
        privacy = a_privacy(**changes)

        assert privacy.reserved_domains == ["example.com"]
        assert privacy.reserved_tlds == ["test"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_privacy(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_privacy().reserved_tlds = ["x"]

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEMockupPrivacyInvalidFictionalPhonePrefixes,
            SEMockupPrivacyInvalidReservedDomains,
            SEMockupPrivacyInvalidReservedTlds,
        ):
            assert issubclass(exception, SEInvalidMockupPrivacyException)
        assert issubclass(SEInvalidMockupPrivacyException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        privacy = a_privacy()

        assert MockupPrivacy.model_validate(privacy.model_dump(by_alias=True)) == privacy
        assert MockupPrivacy.model_validate_json(privacy.model_dump_json(by_alias=True)) == privacy
        assert MockupPrivacy.model_validate(privacy.model_dump()) == privacy
