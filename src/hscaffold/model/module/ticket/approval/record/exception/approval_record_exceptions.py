from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidApprovalRecordException(SEInvalidModelException):
    """Exception raised when an invalid ApprovalRecord is provided."""


class SEApprovalRecordInvalidAccount(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``account`` is provided."""


class SEApprovalRecordInvalidAt(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``at`` is provided."""


class SEApprovalRecordInvalidKind(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEApprovalRecordInvalidPerson(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``person`` is provided."""


class SEApprovalRecordInvalidRole(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``role`` is provided."""


class SEApprovalRecordInvalidSubject(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``subject`` is provided."""


class SEApprovalRecordInvalidSubjectHash(SEInvalidApprovalRecordException):
    """Exception raised when an invalid ``subject-hash`` is provided."""
