from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidApprovalException(SEInvalidModelException):
    """Exception raised when an invalid Approval is provided."""


class SEApprovalInvalidAccount(SEInvalidApprovalException):
    """Exception raised when an invalid ``account`` is provided."""


class SEApprovalInvalidApprovedAt(SEInvalidApprovalException):
    """Exception raised when an invalid ``approved_at`` is provided."""
