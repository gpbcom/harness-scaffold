from __future__ import annotations

from hscaffold.core.exception import SEError


class SECompanyLevelError(SEError):
    """Base class for every error raised while reading or applying a company level."""


class SECompanyLevelCredentialError(SECompanyLevelError):
    """Raised when the company settings hold a credential."""


class SECompanyLevelHashError(SECompanyLevelError):
    """Raised when the company folder in the pack store differs from its pinned hash."""


class SECompanyLevelInvalidError(SECompanyLevelError):
    """Raised when the company configuration holds a key or a value it may not hold."""


class SECompanyLevelLockedKeyError(SECompanyLevelError):
    """Raised when the project sets a key the company locked."""


class SECompanyLevelPinError(SECompanyLevelError):
    """Raised when the lock does not pin the company level that ``extends`` names."""


class SECompanyLevelUnreadableError(SECompanyLevelError):
    """Raised when the company ``harness.yaml`` cannot be read as a mapping."""


class SECompanyLevelUnsignedError(SECompanyLevelError):
    """Raised when the pin of the company level is unsigned."""
