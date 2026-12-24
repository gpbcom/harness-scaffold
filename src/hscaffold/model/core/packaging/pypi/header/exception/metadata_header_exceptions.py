from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidMetadataHeaderException(SEInvalidModelException):
    """Base class of every exception raised while validating a metadata header."""


class SEMetadataHeaderInvalidName(SEInvalidMetadataHeaderException):
    """Raised when ``name`` is invalid."""


class SEMetadataHeaderInvalidValues(SEInvalidMetadataHeaderException):
    """Raised when ``values`` is invalid."""
