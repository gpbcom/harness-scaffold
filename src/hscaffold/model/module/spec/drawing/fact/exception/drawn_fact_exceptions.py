from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDrawnFactException(SEInvalidModelException):
    """Exception raised when an invalid DrawnFact is provided."""


class SEDrawnFactInvalidSection(SEInvalidDrawnFactException):
    """Exception raised when an invalid ``section`` is provided."""


class SEDrawnFactInvalidSource(SEInvalidDrawnFactException):
    """Exception raised when an invalid ``source`` is provided."""


class SEDrawnFactInvalidText(SEInvalidDrawnFactException):
    """Exception raised when an invalid ``text`` is provided."""
