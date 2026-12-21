from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMockupPrivacyException(SEInvalidModelException):
    """Exception raised when an invalid MockupPrivacy is provided."""


class SEMockupPrivacyInvalidFictionalPhonePrefixes(SEInvalidMockupPrivacyException):
    """Exception raised when an invalid ``fictional_phone_prefixes`` is provided."""


class SEMockupPrivacyInvalidReservedDomains(SEInvalidMockupPrivacyException):
    """Exception raised when an invalid ``reserved_domains`` is provided."""


class SEMockupPrivacyInvalidReservedTlds(SEInvalidMockupPrivacyException):
    """Exception raised when an invalid ``reserved_tlds`` is provided."""
