from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSafetyScanQuestionException(SEInvalidModelException):
    """Exception raised when an invalid SafetyScanQuestion is provided."""


class SESafetyScanQuestionInvalidFinding(SEInvalidSafetyScanQuestionException):
    """Exception raised when an invalid ``finding`` is provided."""


class SESafetyScanQuestionInvalidOptions(SEInvalidSafetyScanQuestionException):
    """Exception raised when invalid ``options`` are provided."""
