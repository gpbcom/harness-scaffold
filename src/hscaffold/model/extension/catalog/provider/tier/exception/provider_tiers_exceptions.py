from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProviderTiersException(SEInvalidModelException):
    """Exception raised when an invalid ProviderTiers is provided."""


class SEProviderTiersInvalidName(SEInvalidProviderTiersException):
    """Exception raised when an invalid ``name`` is provided."""
