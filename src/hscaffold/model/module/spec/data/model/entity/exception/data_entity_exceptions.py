from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDataEntityException(SEInvalidModelException):
    """Exception raised when an invalid DataEntity is provided."""


class SEDataEntityDuplicateField(SEInvalidDataEntityException):
    """Exception raised when two fields of an entity share one name ignoring case."""


class SEDataEntityInvalidFields(SEInvalidDataEntityException):
    """Exception raised when an invalid ``fields`` is provided."""


class SEDataEntityInvalidInvariants(SEInvalidDataEntityException):
    """Exception raised when an invalid ``invariants`` is provided."""


class SEDataEntityInvalidKnown(SEInvalidDataEntityException):
    """Exception raised when an invalid ``known`` is provided."""


class SEDataEntityInvalidName(SEInvalidDataEntityException):
    """Exception raised when an invalid ``name`` is provided."""


class SEDataEntityInvalidQuestions(SEInvalidDataEntityException):
    """Exception raised when an invalid ``questions`` is provided."""


class SEDataEntityInvalidRelations(SEInvalidDataEntityException):
    """Exception raised when an invalid ``relations`` is provided."""


class SEDataEntityInvalidStates(SEInvalidDataEntityException):
    """Exception raised when an invalid ``states`` is provided."""
