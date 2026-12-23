from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDataRelationException(SEInvalidModelException):
    """Exception raised when an invalid DataRelation is provided."""


class SEDataRelationInvalidDescription(SEInvalidDataRelationException):
    """Exception raised when an invalid ``description`` is provided."""


class SEDataRelationInvalidTarget(SEInvalidDataRelationException):
    """Exception raised when an invalid ``target`` is provided."""
