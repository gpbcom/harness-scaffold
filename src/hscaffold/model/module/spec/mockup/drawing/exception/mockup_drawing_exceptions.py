from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMockupDrawingException(SEInvalidModelException):
    """Exception raised when an invalid MockupDrawing is provided."""


class SEMockupDrawingInvalidHtml(SEInvalidMockupDrawingException):
    """Exception raised when an invalid ``html`` is provided."""
