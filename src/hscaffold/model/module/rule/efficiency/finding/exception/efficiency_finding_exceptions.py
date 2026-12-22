from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEfficiencyFindingException(SEInvalidModelException):
    """Exception raised when an invalid EfficiencyFinding is provided."""


class SEEfficiencyFindingInvalidLine(SEInvalidEfficiencyFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SEEfficiencyFindingInvalidMessage(SEInvalidEfficiencyFindingException):
    """Exception raised when an invalid ``message`` is provided."""


class SEEfficiencyFindingInvalidSection(SEInvalidEfficiencyFindingException):
    """Exception raised when an invalid ``section`` is provided."""


class SEEfficiencyFindingInvalidSubject(SEInvalidEfficiencyFindingException):
    """Exception raised when an invalid ``subject`` is provided."""
