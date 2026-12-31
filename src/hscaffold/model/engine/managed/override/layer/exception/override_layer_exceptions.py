from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOverrideLayerException(SEInvalidModelException):
    """Exception raised when an invalid OverrideLayer is provided."""


class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException):
    """Exception raised when an invalid ``hash`` is provided."""


class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException):
    """Exception raised when an invalid ``path`` is provided."""
