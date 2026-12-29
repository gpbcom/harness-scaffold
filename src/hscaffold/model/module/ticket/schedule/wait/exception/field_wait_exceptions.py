from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFieldWaitException(SEInvalidModelException):
    """Exception raised when an invalid FieldWait is provided."""


class SEFieldWaitEndBeforeStart(SEInvalidFieldWaitException):
    """Exception raised when a field wait ends before it starts."""


class SEFieldWaitInvalidAfter(SEInvalidFieldWaitException):
    """Exception raised when an invalid ``after`` is provided."""


class SEFieldWaitInvalidEnd(SEInvalidFieldWaitException):
    """Exception raised when an invalid ``end`` is provided."""


class SEFieldWaitInvalidStart(SEInvalidFieldWaitException):
    """Exception raised when an invalid ``start`` is provided."""
