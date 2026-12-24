from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidCatalogueEntryException(SEInvalidModelException):
    """Base class of every exception raised while validating a catalogue entry."""


class SECatalogueEntryInvalidDescription(SEInvalidCatalogueEntryException):
    """Raised when ``description`` is invalid."""


class SECatalogueEntryInvalidName(SEInvalidCatalogueEntryException):
    """Raised when ``name`` is invalid."""


class SECatalogueEntryInvalidSource(SEInvalidCatalogueEntryException):
    """Raised when ``source`` is invalid."""


class SECatalogueEntryInvalidVersion(SEInvalidCatalogueEntryException):
    """Raised when ``version`` is invalid."""
