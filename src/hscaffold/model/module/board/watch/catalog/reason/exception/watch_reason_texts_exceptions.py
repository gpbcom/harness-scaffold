from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWatchReasonTextsException(SEInvalidModelException):
    """Exception raised when an invalid WatchReasonTexts is provided."""


class SEWatchReasonTextsInvalidText(SEInvalidWatchReasonTextsException):
    """Exception raised when an invalid sentence of a reason is provided."""
