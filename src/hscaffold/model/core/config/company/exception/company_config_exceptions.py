from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidCompanyConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating a company configuration."""


class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException):
    """Raised when ``locked`` is invalid."""


class SECompanyConfigInvalidName(SEInvalidCompanyConfigException):
    """Raised when ``name`` is invalid."""


class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException):
    """Raised when ``overrides`` is invalid."""


class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException):
    """Raised when ``settings`` is invalid."""


class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException):
    """Raised when ``source`` is invalid."""
