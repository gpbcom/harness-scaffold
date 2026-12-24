from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearTeamLabelsAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearTeamLabelsAnswer is provided."""


class SELinearTeamLabelsAnswerInvalidTeam(SEInvalidLinearTeamLabelsAnswerException):
    """Exception raised when an invalid ``team`` is provided."""
