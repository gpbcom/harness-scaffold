from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSubIssuePayloadException(SEInvalidModelException):
    """Exception raised when an invalid SubIssuePayload is provided."""


class SESubIssuePayloadInvalidIssue(SEInvalidSubIssuePayloadException):
    """Exception raised when an invalid ``issue`` is provided."""


class SESubIssuePayloadInvalidSubIssue(SEInvalidSubIssuePayloadException):
    """Exception raised when an invalid ``sub_issue`` is provided."""
