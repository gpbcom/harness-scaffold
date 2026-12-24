from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearTeamAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearTeamAnswer is provided."""


class SELinearTeamAnswerInvalidOrganization(SEInvalidLinearTeamAnswerException):
    """Exception raised when an invalid ``organization`` is provided."""


class SELinearTeamAnswerInvalidTeams(SEInvalidLinearTeamAnswerException):
    """Exception raised when an invalid ``teams`` is provided."""
