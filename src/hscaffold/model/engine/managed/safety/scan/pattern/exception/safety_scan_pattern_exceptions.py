from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSafetyScanPatternException(SEInvalidModelException):
    """Exception raised when an invalid SafetyScanPattern is provided."""


class SESafetyScanPatternInvalidKind(SEInvalidSafetyScanPatternException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESafetyScanPatternInvalidName(SEInvalidSafetyScanPatternException):
    """Exception raised when an invalid ``name`` is provided."""


class SESafetyScanPatternInvalidPattern(SEInvalidSafetyScanPatternException):
    """Exception raised when an invalid ``pattern`` is provided."""


class SESafetyScanPatternInvalidWhat(SEInvalidSafetyScanPatternException):
    """Exception raised when an invalid ``what`` is provided."""
