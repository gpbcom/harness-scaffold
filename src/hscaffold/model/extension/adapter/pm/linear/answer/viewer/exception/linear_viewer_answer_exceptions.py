from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearViewerAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearViewerAnswer is provided."""


class SELinearViewerAnswerInvalidViewer(SEInvalidLinearViewerAnswerException):
    """Exception raised when an invalid ``viewer`` is provided."""
