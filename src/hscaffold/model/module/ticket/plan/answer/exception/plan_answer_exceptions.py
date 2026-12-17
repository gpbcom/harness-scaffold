from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPlanAnswerException(SEInvalidModelException):
    """Exception raised when an invalid PlanAnswer is provided."""


class SEPlanAnswerInvalidAssumptions(SEInvalidPlanAnswerException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SEPlanAnswerInvalidTasks(SEInvalidPlanAnswerException):
    """Exception raised when an invalid ``tasks`` is provided."""
