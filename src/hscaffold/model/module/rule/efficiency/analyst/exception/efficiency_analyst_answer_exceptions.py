from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException):
    """Exception raised when an invalid EfficiencyAnalystAnswer is provided."""


class SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException):
    """Exception raised when an invalid ``report`` is provided."""
