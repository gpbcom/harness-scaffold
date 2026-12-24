from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreateLabelAnswerException(SEInvalidModelException):
    """Exception raised when an invalid CreateLabelAnswer is provided."""


class SECreateLabelAnswerInvalidCreateLabel(SEInvalidCreateLabelAnswerException):
    """Exception raised when an invalid ``create_label`` is provided."""
