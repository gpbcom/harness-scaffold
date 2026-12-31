from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidCompanyReferenceException(SEInvalidModelException):
    """Base class of every exception raised while validating a company reference."""


class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException):
    """Raised when a ``<url>@<version>`` text is invalid."""


class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException):
    """Raised when the ``url`` is invalid."""


class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException):
    """Raised when the ``version`` is invalid."""
