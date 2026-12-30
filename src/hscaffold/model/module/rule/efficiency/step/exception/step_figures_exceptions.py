from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStepFiguresException(SEInvalidModelException):
    """Exception raised when an invalid StepFigures is provided."""


class SEStepFiguresInvalidCost(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``cost`` is provided."""


class SEStepFiguresInvalidFindings(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEStepFiguresInvalidRework(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``rework`` is provided."""


class SEStepFiguresInvalidShaping(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``shaping`` is provided."""


class SEStepFiguresInvalidTask(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``task`` is provided."""


class SEStepFiguresInvalidTicket(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEStepFiguresInvalidTimeS(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``time_s`` is provided."""


class SEStepFiguresInvalidTokens(SEInvalidStepFiguresException):
    """Exception raised when an invalid ``tokens`` is provided."""
