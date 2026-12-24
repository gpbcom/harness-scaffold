from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidViewerAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ViewerAnswer is provided."""


class SEViewerAnswerInvalidViewer(SEInvalidViewerAnswerException):
    """Exception raised when an invalid ``viewer`` is provided."""
