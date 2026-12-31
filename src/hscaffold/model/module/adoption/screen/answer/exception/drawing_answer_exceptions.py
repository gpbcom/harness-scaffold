from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDrawingAnswerException(SEInvalidModelException):
    """Exception raised when an invalid DrawingAnswer is provided."""


class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException):
    """Exception raised when an invalid ``page`` is provided."""
