from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCarriedTaskException(SEInvalidModelException):
    """Exception raised when an invalid CarriedTask is provided."""


class SECarriedTaskInvalidEntries(SEInvalidCarriedTaskException):
    """Exception raised when an invalid ``entries`` is provided."""
