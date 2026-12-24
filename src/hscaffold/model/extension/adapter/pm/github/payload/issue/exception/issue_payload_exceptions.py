from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIssuePayloadException(SEInvalidModelException):
    """Exception raised when an invalid IssuePayload is provided."""


class SEIssuePayloadInvalidIssue(SEInvalidIssuePayloadException):
    """Exception raised when an invalid ``issue`` is provided."""
