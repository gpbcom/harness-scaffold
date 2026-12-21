from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Pattern

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.privacy.exception import (
    SEMockupPrivacyInvalidFictionalPhonePrefixes,
    SEMockupPrivacyInvalidReservedDomains,
    SEMockupPrivacyInvalidReservedTlds,
)


class MockupPrivacy(BaseModel):
    """The privacy catalogue: what a mock-up may show in place of personal data.

    Attributes:
        DOMAIN_PATTERN (ClassVar[Pattern[str]]): A domain of labels of ``a-z``, ``0-9`` and ``-``, with a dot.
        TLD_PATTERN (ClassVar[Pattern[str]]): One label with no dot.
        DIGITS_PATTERN (ClassVar[Pattern[str]]): Digits only.
        reserved_domains (List[str]): The domains reserved for examples.
        reserved_tlds (List[str]): The top-level domains reserved for tests.
        fictional_phone_prefixes (List[str]): The digit prefixes of fictional phone numbers.
    """

    DOMAIN_PATTERN: ClassVar[Pattern[str]] = re.compile(r"[a-z0-9-]+(\.[a-z0-9-]+)+")
    TLD_PATTERN: ClassVar[Pattern[str]] = re.compile(r"[a-z0-9-]+")
    DIGITS_PATTERN: ClassVar[Pattern[str]] = re.compile(r"[0-9]+")

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    reserved_domains: List[str] = Field(description="The domains reserved for examples.")
    reserved_tlds: List[str] = Field(description="The top-level domains reserved for tests.")
    fictional_phone_prefixes: List[str] = Field(
        default=[], description="The digit prefixes of fictional phone numbers."
    )

    @field_validator("reserved_domains", mode="before")
    def validate_reserved_domains(cls, value: JsonValue) -> List[str]:
        """Check that ``reserved_domains`` is a non-empty list of domains, stripped and lower-cased.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The domains.

        Raises:
            SEMockupPrivacyInvalidReservedDomains: If the value is no list, is empty or holds a bad domain.
        """
        if not isinstance(value, list) or not value:
            raise SEMockupPrivacyInvalidReservedDomains(
                f"Invalid reserved-domains: {value!r}.", "Must be a list of at least one domain."
            )
        domains = [item.strip().lower() if isinstance(item, str) else "" for item in value]
        if not all(cls.DOMAIN_PATTERN.fullmatch(domain) for domain in domains):
            raise SEMockupPrivacyInvalidReservedDomains(
                f"Invalid reserved-domains: {value!r}.", "Every item must be a domain with at least one dot."
            )
        return domains

    @field_validator("reserved_tlds", mode="before")
    def validate_reserved_tlds(cls, value: JsonValue) -> List[str]:
        """Check that ``reserved_tlds`` is a non-empty list of labels, stripped and lower-cased.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The top-level domains.

        Raises:
            SEMockupPrivacyInvalidReservedTlds: If the value is no list, is empty or holds a bad label.
        """
        if not isinstance(value, list) or not value:
            raise SEMockupPrivacyInvalidReservedTlds(
                f"Invalid reserved-tlds: {value!r}.", "Must be a list of at least one label."
            )
        tlds = [item.strip().lower() if isinstance(item, str) else "" for item in value]
        if not all(cls.TLD_PATTERN.fullmatch(tld) for tld in tlds):
            raise SEMockupPrivacyInvalidReservedTlds(
                f"Invalid reserved-tlds: {value!r}.", "Every item must be one label with no dot."
            )
        return tlds

    @field_validator("fictional_phone_prefixes", mode="before")
    def validate_fictional_phone_prefixes(cls, value: JsonValue) -> List[str]:
        """Check that ``fictional_phone_prefixes`` is a list of digit strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The prefixes, empty when the value is ``None``.

        Raises:
            SEMockupPrivacyInvalidFictionalPhonePrefixes: If the value is no list or holds a non-digit item.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEMockupPrivacyInvalidFictionalPhonePrefixes(
                f"Invalid fictional-phone-prefixes: {value!r}.", "Must be a list of digit strings."
            )
        prefixes = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(cls.DIGITS_PATTERN.fullmatch(prefix) for prefix in prefixes):
            raise SEMockupPrivacyInvalidFictionalPhonePrefixes(
                f"Invalid fictional-phone-prefixes: {value!r}.", "Every item must be a non-empty string of digits."
            )
        return prefixes
