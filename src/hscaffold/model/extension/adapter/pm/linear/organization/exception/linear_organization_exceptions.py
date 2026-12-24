from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearOrganizationException(SEInvalidModelException):
    """Exception raised when an invalid LinearOrganization is provided."""


class SELinearOrganizationInvalidUrlKey(SEInvalidLinearOrganizationException):
    """Exception raised when an invalid ``url_key`` is provided."""
