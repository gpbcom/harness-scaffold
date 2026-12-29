from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAreaKindException(SEInvalidModelException):
    """Exception raised when an invalid AreaKind is provided."""


class SEAreaKindInvalidKind(SEInvalidAreaKindException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEAreaKindInvalidLabel(SEInvalidAreaKindException):
    """Exception raised when an invalid ``label`` is provided."""


class SEAreaKindInvalidPattern(SEInvalidAreaKindException):
    """Exception raised when an invalid ``pattern`` is provided."""
