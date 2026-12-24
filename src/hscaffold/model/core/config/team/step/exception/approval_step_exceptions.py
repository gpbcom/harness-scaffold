from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidApprovalStepException(SEInvalidModelException):
    """Exception raised when an invalid ApprovalStep is provided."""


class SEApprovalStepInvalidKind(SEInvalidApprovalStepException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEApprovalStepInvalidRoles(SEInvalidApprovalStepException):
    """Exception raised when an invalid ``roles`` is provided."""
