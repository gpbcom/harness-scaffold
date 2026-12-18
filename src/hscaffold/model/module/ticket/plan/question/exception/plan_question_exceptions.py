from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPlanQuestionException(SEInvalidModelException):
    """Exception raised when an invalid PlanQuestion is provided."""


class SEPlanQuestionInvalidFinding(SEInvalidPlanQuestionException):
    """Exception raised when an invalid ``finding`` is provided."""


class SEPlanQuestionInvalidKind(SEInvalidPlanQuestionException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPlanQuestionInvalidOptions(SEInvalidPlanQuestionException):
    """Exception raised when invalid ``options`` are provided."""


class SEPlanQuestionInvalidSubject(SEInvalidPlanQuestionException):
    """Exception raised when an invalid ``subject`` is provided."""


class SEPlanQuestionInvalidTarget(SEInvalidPlanQuestionException):
    """Exception raised when an invalid ``target`` is provided."""


class SEPlanQuestionInvalidTaskIds(SEInvalidPlanQuestionException):
    """Exception raised when invalid ``task_ids`` are provided."""
