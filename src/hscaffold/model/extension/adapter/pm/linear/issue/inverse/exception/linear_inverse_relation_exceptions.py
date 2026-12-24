from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearInverseRelationException(SEInvalidModelException):
    """Exception raised when an invalid LinearInverseRelation is provided."""


class SELinearInverseRelationInvalidIssue(SEInvalidLinearInverseRelationException):
    """Exception raised when an invalid ``issue`` is provided."""


class SELinearInverseRelationInvalidType(SEInvalidLinearInverseRelationException):
    """Exception raised when an invalid ``type`` is provided."""
