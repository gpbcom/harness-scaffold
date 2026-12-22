from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFiledCustomerIssueException(SEInvalidModelException):
    """Exception raised when an invalid FiledCustomerIssue is provided."""


class SEFiledCustomerIssueBoardMismatch(SEInvalidFiledCustomerIssueException):
    """Exception raised when an issue on the board carries a board problem."""


class SEFiledCustomerIssueInvalidBoardProblem(SEInvalidFiledCustomerIssueException):
    """Exception raised when an invalid ``board_problem`` is provided."""


class SEFiledCustomerIssueInvalidFlag(SEInvalidFiledCustomerIssueException):
    """Exception raised when an invalid flag is provided."""


class SEFiledCustomerIssueInvalidLabels(SEInvalidFiledCustomerIssueException):
    """Exception raised when invalid ``labels`` are provided."""
