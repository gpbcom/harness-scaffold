from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFiledIssueException(SEInvalidModelException):
    """Exception raised when an invalid FiledIssue is provided."""


class SEFiledIssueInvalidFingerprint(SEInvalidFiledIssueException):
    """Exception raised when an invalid ``fingerprint`` is provided."""


class SEFiledIssueInvalidKind(SEInvalidFiledIssueException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEFiledIssueInvalidToolId(SEInvalidFiledIssueException):
    """Exception raised when an invalid ``tool_id`` is provided."""


class SEFiledIssueInvalidUrl(SEInvalidFiledIssueException):
    """Exception raised when an invalid ``url`` is provided."""
